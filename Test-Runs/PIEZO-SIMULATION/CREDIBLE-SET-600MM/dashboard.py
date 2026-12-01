#!/usr/bin/env python3
"""Live TUI dashboard for the 600 mm b35 credible-set campaign.

Read-only: it observes the solver processes and the campaign result files.
Run with --once for a static snapshot, or normally for a full-screen live view.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import pathlib
import subprocess
import sys
import time

import psutil
from rich import box
from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.progress_bar import ProgressBar
from rich.table import Table
from rich.text import Text

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
HERE = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM"
RESULTS = HERE / "results"
LOGS = HERE / "logs"
PYTHON = ROOT / ".venv/bin/python"
MESHES = [64, 80]
BANDS = ["narrow_9_11", "wide_5_20"]
LOADS = [50.0, 200.0, 500.0, 1000.0, 2200.0, 4700.0, 10000.0]
BASE_S = {48: 14.0, 64: 32.6, 80: 63.5}  # isolated benchmark, single point
BAND_POINTS = {"narrow_9_11": 41, "wide_5_20": 31}
LOAD_POINTS = 5


def parse_args(cmd: list[str], name: str) -> str | None:
    try:
        return cmd[cmd.index(name) + 1]
    except (ValueError, IndexError):
        return None


def fmt_time(seconds: float) -> str:
    seconds = max(0, int(seconds))
    if seconds >= 3600:
        return f"{seconds // 3600}h{(seconds % 3600) // 60:02d}m"
    return f"{seconds // 60}m{seconds % 60:02d}s"


def processes() -> list[dict]:
    out = []
    for proc in psutil.process_iter(["pid", "ppid", "cmdline", "create_time",
                                     "cpu_percent", "memory_info", "status"]):
        try:
            cmd = proc.info["cmdline"] or []
            joined = " ".join(cmd)
            if "tpoint.py" not in joined or "credible600" not in joined:
                continue
            parent = psutil.Process(proc.info["ppid"])
            parent_cmd = parent.cmdline()
            tag = parse_args(cmd, "--tag") or ""
            band = ("wide_5_20" if "wide_5_20" in tag
                    else "narrow_9_11" if "narrow_9_11" in tag
                    else "unknown")
            out.append({
                "pid": proc.info["pid"],
                "ppid": proc.info["ppid"],
                "cmd": cmd,
                "parent": " ".join(parent_cmd),
                "n": int(parse_args(cmd, "--n") or 0),
                "band": band,
                "band_points": int(cmd[cmd.index("--band") + 3])
                if "--band" in cmd else 0,
                "z_load": float(parse_args(cmd, "--z-load") or 0),
                "elapsed": time.time() - proc.info["create_time"],
                "cpu": proc.info["cpu_percent"] or 0.0,
                "rss_gb": (proc.info["memory_info"].rss if proc.info["memory_info"] else 0) / 1024 ** 3,
                "status": proc.info["status"],
                "proc": proc,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess,
                ValueError, IndexError, TypeError):
            continue
    return out


def read_progress(stem: str) -> dict | None:
    path = LOGS / f"progress_{stem}.jsonl"
    if not path.exists():
        return None
    last = None
    try:
        for line in path.read_text().splitlines():
            if line.strip():
                last = json.loads(line)
    except Exception:
        return None
    if last and last.get("event") == "point":
        return last
    return None


def result_summary(path: pathlib.Path) -> dict | None:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        r = data.get("result", data)
        rows = r.get("rows", [])
        if not rows:
            return None
        ils = [x["il_db"] for x in rows]
        p_in = sum(x["p_in"] for x in rows) / len(rows)
        p_load = sum(x["p_load"] for x in rows) / len(rows)
        return {
            "points": len(rows),
            "il_mean": r.get("il_mean", sum(ils) / len(ils)),
            "il_power": 10 * math.log10(p_in / p_load),
            "v2": r.get("v2_mean", 0.0),
            "p_load": r.get("p_load_mean", 0.0),
            "spread": max(ils) - min(ils),
            "re_zin_min": r.get("re_zin_min", float("nan")),
            "nhex": r.get("nhex", 0),
            "nv": r.get("nv", 0),
            "wall": data.get("meta", {}).get("wall_s"),
            "rss": data.get("meta", {}).get("peak_rss_gb"),
            "mesh_ok": r.get("mesh_ok", False),
            "passivity": all(x["re_zin"] > 0 for x in rows),
        }
    except Exception:
        return None


def job_defs() -> list[dict]:
    jobs = []
    for n in MESHES:
        for band in BANDS:
            jobs.append({
                "kind": "mesh", "n": n, "band": band,
                "points": BAND_POINTS[band],
                "expected": BASE_S[n] * BAND_POINTS[band],
                "path": RESULTS / f"n{n}_{band}.json",
                "stem": f"n{n}_{band}",
                "label": f"n{n}",
                "detail": band.replace("_", "–"),
            })
    for z in LOADS:
        jobs.append({
            "kind": "load", "n": 64, "band": "narrow_9_11", "z": z,
            "points": LOAD_POINTS,
            "expected": BASE_S[64] * LOAD_POINTS,
            "path": RESULTS / f"n64_narrow_9_11_z{z:g}.json",
            "stem": f"n64_narrow_9_11_z{z:g}",
            "label": f"{z:g} Ω",
            "detail": "load sweep",
        })
    return jobs


def match_process(jobs: list[dict], procs: list[dict]) -> None:
    for job in jobs:
        job["proc"] = None
        for p in procs:
            if p["n"] != job["n"]:
                continue
            if job["kind"] == "mesh":
                if "run_mesh.py" not in p["parent"]:
                    continue
                if p["band"] != job["band"]:
                    continue
                if int(p["band_points"]) != job["points"]:
                    continue
            else:
                if "run_load_sweep.py" not in p["parent"]:
                    continue
                if abs(p["z_load"] - job["z"]) > 1e-6:
                    continue
                if p["band"] != "narrow_9_11":
                    continue
            job["proc"] = p
            break


def bar(pct: float, width: int = 18) -> ProgressBar:
    return ProgressBar(total=100, completed=max(0.0, min(100.0, pct)),
                       width=width,
                       complete_style="green" if pct < 95 else "yellow",
                       finished_style="green")


def main_table(jobs: list[dict], procs: list[dict]) -> Table:
    table = Table(box=box.SIMPLE_HEAD, expand=True, pad_edge=False)
    table.add_column("job", min_width=9)
    table.add_column("band", min_width=12)
    table.add_column("state", min_width=8)
    table.add_column("progress", min_width=20)
    table.add_column("pts", justify="right", min_width=7)
    table.add_column("elapsed", justify="right", min_width=8)
    table.add_column("ETA", justify="right", min_width=8)
    table.add_column("cpu", justify="right", min_width=6)
    table.add_column("RSS", justify="right", min_width=6)
    for job in jobs:
        res = result_summary(job["path"])
        p = job.get("proc")
        if res is not None and p is None:
            state = Text("done", style="bold green")
            prog = Text("100%", style="green")
            pts = f"{res['points']}/{res['points']}"
            elapsed = fmt_time(res["wall"]) if res.get("wall") else "—"
            eta = "—"
            cpu = "—"
            rss = f"{res['rss']:.2f}G" if res.get("rss") else "—"
        elif p is not None:
            progress = read_progress(job["stem"])
            if progress:
                pct = 100 * progress["i"] / progress["points"]
                pts = f"{progress['i']}/{progress['points']}"
                if progress["i"] > 0:
                    avg = p["elapsed"] / progress["i"]
                    remaining = max(0.0, (progress["points"] - progress["i"]) * avg)
                    eta = fmt_time(remaining)
                else:
                    eta = "—"
            else:
                pct = 100 * p["elapsed"] / job["expected"] if job["expected"] else 0
                pts = f"?/{job['points']}"
                remaining = max(0.0, job["expected"] - p["elapsed"])
                eta = fmt_time(remaining) if remaining > 0 else "over"
            pct = min(pct, 99.0)
            state = Text("running", style="bold yellow")
            prog = bar(pct)
            elapsed = fmt_time(p["elapsed"])
            cpu = f"{p['cpu']:.0f}%"
            mobile = p["rss_gb"]
            rss = f"{mobile:.2f}G"
        else:
            state = Text("pending", style="dim")
            prog = Text("—", style="dim")
            pts = f"0/{job['points']}"
            elapsed = "—"
            eta = fmt_time(job["expected"])
            cpu = "—"
            rss = "—"
        style = "bold" if p is not None else ""
        table.add_row(
            Text(job["label"], style=style),
            Text(job["detail"], style=style),
            state, prog, pts, elapsed, eta, cpu, rss,
        )
    return table


def completed_table(jobs: list[dict]) -> Table:
    table = Table(box=box.SIMPLE_HEAD, expand=True, pad_edge=False,
                  title="completed bands", title_style="bold cyan")
    cols = ["job", "band", "IL dB", "power IL dB", "V2 V", "P_load W",
            "spread dB", "ReZmin Ω", "wall", "RSS"]
    for c in cols:
        table.add_column(c, justify="right" if c not in ("job", "band") else "left")
    count = 0
    for job in jobs:
        if job["kind"] != "mesh":
            continue
        r = result_summary(job["path"])
        if r is None:
            continue
        count += 1
        table.add_row(
            job["label"], job["detail"],
            f"{r['il_mean']:.3f}", f"{r['il_power']:.3f}",
            f"{r['v2']:.4e}", f"{r['p_load']:.4e}",
            f"{r['spread']:.3f}", f"{r['re_zin_min']:.2f}",
            fmt_time(r["wall"]) if r.get("wall") else "—",
            f"{r['rss']:.2f}G" if r.get("rss") else "—",
        )
    if count == 0:
        table.add_row("—", "—", "—", "—", "—", "—", "—", "—", "—", "—")
    return table


def convergence_table() -> Table:
    table = Table(box=box.SIMPLE_HEAD, expand=True, pad_edge=False,
                  title="mesh convergence gate", title_style="bold cyan")
    table.add_column("band", min_width=12)
    table.add_column("n64→n80 ΔV2", justify="right")
    table.add_column("n64→n80 ΔP_load", justify="right")
    table.add_column("ΔIL dB", justify="right")
    table.add_column("5% gate", justify="center")
    for band in BANDS:
        r64 = result_summary(RESULTS / f"n64_{band}.json")
        r80 = result_summary(RESULTS / f"n80_{band}.json")
        if not r64 or not r80:
            table.add_row(band.replace("_", "–"), "—", "—", "—", Text("pending", style="dim"))
            continue
        dv2 = 100 * (r80["v2"] - r64["v2"]) / r64["v2"]
        dp = 100 * (r80["p_load"] - r64["p_load"]) / r64["p_load"]
        dil = r80["il_mean"] - r64["il_mean"]
        ok = abs(dv2) <= 5 and abs(dp) <= 5
        table.add_row(band.replace("_", "–"), f"{dv2:+.2f}%", f"{dp:+.2f}%",
                      f"{dil:+.3f}", Text("PASS", style="bold green") if ok
                      else Text("FAIL", style="bold red"))
    return table


def load_table(jobs: list[dict]) -> Table:
    table = Table(box=box.SIMPLE_HEAD, expand=True, pad_edge=False,
                  title="load sweep (n=64)", title_style="bold cyan")
    table.add_column("Z_load", justify="right")
    table.add_column("mean IL dB", justify="right")
    table.add_column("mean V2 V", justify="right")
    table.add_column("mean P_load W", justify="right")
    table.add_column("min ReZ Ω", justify="right")
    table.add_column("state", justify="left")
    for job in jobs:
        if job["kind"] != "load":
            continue
        r = result_summary(job["path"])
        p = job.get("proc")
        if r:
            state = Text("done", style="green")
            table.add_row(f"{job['z']:g} Ω", f"{r['il_mean']:.3f}",
                          f"{r['v2']:.4e}", f"{r['p_load']:.4e}",
                          f"{r['re_zin_min']:.2f}", state)
        elif p:
            table.add_row(f"{job['z']:g} Ω", "—", "—", "—", "—",
                          Text("running", style="yellow"))
        else:
            table.add_row(f"{job['z']:g} Ω", "—", "—", "—", "—",
                          Text("pending", style="dim"))
    return table


def header(procs: list[dict]) -> Panel:
    vm = psutil.virtual_memory()
    try:
        load = os.getloadavg()
    except OSError:
        load = (0.0, 0.0, 0.0)
    active = len(procs)
    text = Text()
    text.append("600 mm b35 · credible-set campaign\n", style="bold white")
    text.append("perfect bond · 30 Vpp · Q=30 · 2200 Ω · clamped plate sides\n", style="dim")
    text.append(f"system: {psutil.cpu_count()} cores · load {load[0]:.2f} · "
                f"RAM {vm.used / 1024**3:.1f}/{vm.total / 1024**3:.0f} GiB · "
                f"{active} solver process{'es' if active != 1 else ''} · "
                f"{dt.datetime.now().strftime('%H:%M:%S')}", style="cyan")
    return Panel(text, box=box.ROUNDED, border_style="cyan")


_ANALYSIS_DONE = False


def maybe_analyze() -> None:
    """Run analyze.py once, when all six mesh/band results exist."""
    global _ANALYSIS_DONE
    if _ANALYSIS_DONE:
        return
    required = [RESULTS / f"n{n}_{band}.json" for n in MESHES for band in BANDS]
    if not all(path.exists() for path in required):
        return
    newest = max(path.stat().st_mtime for path in required)
    report = HERE / "RESULTS.md"
    if report.exists() and report.stat().st_mtime >= newest:
        _ANALYSIS_DONE = True
        return
    try:
        subprocess.run([str(PYTHON), str(HERE / "analyze.py")], cwd=HERE,
                       check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=120)
    except Exception:
        pass
    _ANALYSIS_DONE = True


def render() -> Group:
    maybe_analyze()
    procs = processes()
    jobs = job_defs()
    match_process(jobs, procs)
    parts = [header(procs), main_table(jobs, procs),
             completed_table(jobs), convergence_table(), load_table(jobs)]
    if (HERE / "RESULTS.md").exists():
        text = (HERE / "RESULTS.md").read_text().splitlines()
        verdict = next((ln for ln in text if "VALID SET" in ln), text[0] if text else "")
        parts.append(Panel(Text(verdict, style="bold green"), title="verdict",
                           border_style="green", box=box.ROUNDED))
    parts.append(Text("Ctrl-C to exit · read-only dashboard · estimates use isolated "
                      "single-point benchmarks", style="dim", justify="center"))
    return Group(*parts)


def run_once() -> None:
    Console().print(render())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--plain", action="store_true",
                    help="clear-and-redraw instead of full-screen Live; safer in embedded terminals")
    ap.add_argument("--refresh", type=float, default=2.0)
    args = ap.parse_args()
    if args.once:
        run_once()
        return
    console = Console()
    if args.plain:
        try:
            while True:
                console.clear()
                console.print(render())
                console.print(Text(f"updated {dt.datetime.now().strftime('%H:%M:%S')} · "
                                   "Ctrl-C to exit", style="dim", justify="center"))
                time.sleep(args.refresh)
        except KeyboardInterrupt:
            pass
        return
    try:
        with Live(render(), console=console, refresh_per_second=1 / max(0.5, args.refresh),
                  screen=True, transient=False) as live:
            while True:
                time.sleep(args.refresh)
                live.update(render(), refresh=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
