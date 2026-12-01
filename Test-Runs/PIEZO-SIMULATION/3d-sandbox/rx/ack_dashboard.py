#!/usr/bin/env python3
"""ack_dashboard.py — live TUI for the active-feedback ACK study.

Purpose-built for this phase, separate from 3d-sandbox/dashboard.py (which polls
a status.json frozen since the anchor-model phase and will always read STALE).

Tracks:
  * the progress beacon written by ack_reverse.py / ack_env.py
  * the running solver process (pid, cpu, rss, elapsed) — only this study's,
    never the parent agent's
  * reverse-path results as they land: V_tx per tag drive, with SNR verdicts
  * the stage table and the detectability gate
  * a log tail

Controls
    q  quit        p  pause/resume        +/-  scroll the log

Usage
    python3 ack_dashboard.py
    python3 ack_dashboard.py --once       # one frame, for piping
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

try:
    from rich.align import Align
    from rich.console import Console, Group
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
except ImportError:
    print("rich is required", file=sys.stderr)
    sys.exit(2)

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
PROGRESS = RESULTS / "_ack_progress.json"
REVERSE = RESULTS / "ack_reverse.json"
ENV = RESULTS / "ack_env.json"
LOGS = [HERE / "ack_reverse.log", HERE / "ack_env.log"]

REQUIRED_SNR_DB = 10.0
DRIVE_LEVELS = [1, 2, 5, 10, 20]

STAGES = [
    ("A", "backscatter envelope", "ack_env.py", "DONE — not viable"),
    ("R", "reverse path (active ACK)", "ack_reverse.py", "RUNNING"),
    ("B", "realistic R_on / wiring", "ack_real.py", "not started"),
    ("C", "detectability vs noise", "ack_detect.py", "in R"),
]


def read_json(p: Path):
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def human_age(s: float) -> str:
    if s < 90:
        return f"{s:.0f}s"
    if s < 5400:
        return f"{s/60:.0f}m {s%60:.0f}s"
    return f"{s/3600:.1f}h"


def find_solver() -> dict | None:
    """Locate this study's solver. Never touches the parent agent's processes."""
    try:
        out = subprocess.run(["pgrep", "-af", "ack_reverse.py|ack_env.py"],
                             capture_output=True, text=True, timeout=2).stdout
    except Exception:
        return None
    for line in out.splitlines():
        if "pgrep" in line or "ack_dashboard" in line:
            continue
        parts = line.split(None, 1)
        if len(parts) < 2:
            continue
        pid = parts[0]
        try:
            stat = subprocess.run(["ps", "-o", "pcpu=,rss=,etimes=", "-p", pid],
                                  capture_output=True, text=True,
                                  timeout=2).stdout.split()
            if len(stat) >= 3:
                return {"pid": pid, "cpu": float(stat[0]),
                        "rss_mb": int(stat[1]) / 1024.0,
                        "elapsed_s": float(stat[2])}
        except Exception:
            continue
    return None


def tail_log(n: int = 8) -> list[str]:
    for p in LOGS:
        if p.exists():
            try:
                return p.read_text(errors="replace").splitlines()[-n:]
            except Exception:
                continue
    return []


# ---------------------------------------------------------------- panels
def head() -> Panel:
    t = Text()
    t.append("ACTIVE-FEEDBACK ACK  ", style="bold bright_white")
    t.append("reverse path · tag drives → TX listens  ", style="cyan")
    t.append("b35 · 6 mm 316L", style="dim")
    return Panel(Align.left(t), border_style="bright_black")


def progress() -> Panel:
    p = read_json(PROGRESS)
    solver = find_solver()
    if not p:
        return Panel(
            Align.center(Text("no progress beacon yet", style="dim italic"),
                         vertical="middle"),
            title="progress", title_align="left", border_style="dim")

    frac = float(p.get("frac", 0.0))
    done, total = p.get("done", 0), p.get("total", 0)
    age = time.time() - float(p.get("updated", time.time()))

    eta = "n/a"
    if solver and done and solver.get("elapsed_s"):
        per = solver["elapsed_s"] / done
        eta = human_age(max(0.0, total - done) * per)

    hb = "live" if age < 60 else ("slow" if age < 300 else "STALE")
    hb_style = "green" if age < 60 else ("yellow" if age < 300 else "red")

    width = 58
    bar = Text()
    bar.append("━" * int(frac * width), style="bright_green")
    bar.append("━" * (width - int(frac * width)), style="grey30")

    h = Text()
    h.append(f"{frac*100:5.1f}%  ", style="bold")
    h.append(f"{p.get('stage', '?')}  ", style="cyan")
    h.append(f"{done}/{total}", style="dim")
    if "drive_vpp" in p:
        h.append(f"   tag {float(p['drive_vpp']):.0f} Vpp", style="dim")
    if "f_hz" in p:
        h.append(f"   f={float(p['f_hz'])/1000:.2f} kHz", style="dim")
    if "last_vtx_mV" in p:
        v = float(p["last_vtx_mV"])
        col = "green" if v > 1 else ("yellow" if v > 0.1 else "red")
        h.append("   V_tx ", style="dim")
        h.append(f"{v:.2f} mV", style=col)

    f = Text()
    f.append(f"eta {eta}", style="dim")
    f.append("   heartbeat ", style="dim")
    f.append(hb, style=hb_style)
    f.append(f" ({age:.0f}s)", style="dim")

    return Panel(Group(h, bar, f), title="progress", title_align="left",
                 border_style="cyan")


def reverse_panel() -> Panel:
    data = read_json(REVERSE)
    n_done = len(DRIVE_LEVELS)
    if not data:
        return Panel(Text("waiting for first drive level to complete",
                          style="dim italic"),
                     title="reverse path — V_tx per tag drive",
                     title_align="left", border_style="dim")
    partial = f"  ({len(data)}/{n_done} drive levels)" if len(data) < n_done else ""

    t = Table(expand=True, border_style="dim", pad_edge=False)
    t.add_column("tag drive", justify="right", width=10, style="cyan")
    t.add_column("V_tx max", justify="right", width=10)
    t.add_column("V_tx med", justify="right", width=10)
    t.add_column("SNR quiet", justify="right", width=10)
    t.add_column("SNR CMOS", justify="right", width=10)
    t.add_column("verdict", width=8)

    for res in data:
        rows = res.get("rows", [])
        if not rows:
            continue
        v = sorted(r["V_tx_mV"] for r in rows)
        med, vmax = v[len(v) // 2], v[-1]
        med_rms = med * 1e-3 / math.sqrt(2.0)
        snr_q = 20 * math.log10(med_rms / 0.30e-6) if med > 0 else -99
        snr_c = 20 * math.log10(med_rms / 1.0e-6) if med > 0 else -99
        col = "green" if snr_q > REQUIRED_SNR_DB else "red"
        verdict = "PASS" if snr_q > REQUIRED_SNR_DB else "fail"
        t.add_row(f"{res['drive_vpp']:.0f} Vpp", f"{vmax:.2f} mV",
                  f"{med:.2f} mV", f"[{col}]{snr_q:.0f} dB[/{col}]",
                  f"[{col}]{snr_c:.0f} dB[/{col}]",
                  f"[{col}]{verdict}[/{col}]")

    return Panel(t, title="reverse path — V_tx per tag drive" + partial,
                 title_align="left", border_style="green")


def env_panel() -> Panel:
    data = read_json(ENV)
    if not data:
        return Panel(Text("no ack_env.json", style="dim italic"),
                     title="Stage A (backscatter) — for contrast",
                     title_align="left", border_style="dim")
    d = sorted(r["depth_pct"] for r in data["rows"])
    med = d[len(d) // 2]
    t = Text()
    t.append("median depth ", style="dim")
    t.append(f"{med:.4f}%", style="bold red")
    t.append("   peak ")
    t.append(f"{d[-1]:.3f}%", style="red")
    t.append("   →  ", style="dim")
    t.append("NOT VIABLE", style="bold red")
    return Panel(t, title="Stage A (backscatter) — for contrast",
                 title_align="left", border_style="red")


def stages() -> Panel:
    t = Table(expand=True, border_style="dim", pad_edge=False)
    t.add_column("st", width=3, style="bold")
    t.add_column("what")
    t.add_column("script", style="dim", width=16)
    t.add_column("state", width=20)
    colours = {"A": "red", "R": "cyan", "B": "yellow", "C": "yellow"}
    for st, what, script, state in STAGES:
        c = colours[st]
        t.add_row(f"[{c}]{st}[/{c}]", what, script, f"[{c}]{state}[/{c}]")
    return Panel(t, title="stages", title_align="left", border_style="dim")


def process_panel() -> Panel:
    s = find_solver()
    if not s:
        return Panel(Text("no solver running", style="dim italic"),
                     title="solver (this study)", title_align="left",
                     border_style="dim")
    g = Table.grid(padding=(0, 1))
    g.add_column(style="dim", width=9)
    g.add_column()
    g.add_row("pid", s["pid"])
    g.add_row("cpu", f"{s['cpu']:.0f}%")
    g.add_row("rss", f"{s['rss_mb']:.0f} MB")
    g.add_row("elapsed", human_age(s["elapsed_s"]))
    return Panel(g, title="solver (this study)", title_align="left",
                 border_style="bright_blue")


def system_panel() -> Panel:
    try:
        load = open("/proc/loadavg").read().split()[:3]
        mem = {}
        for line in open("/proc/meminfo"):
            k, v = line.split(":", 1)
            mem[k] = int(v.split()[0]) / 1024.0
        avail = mem.get("MemAvailable", 0) / 1024.0
        total = mem.get("MemTotal", 1) / 1024.0
    except Exception:
        load, avail, total = ["?", "?", "?"], 0, 1
    g = Table.grid(padding=(0, 1))
    g.add_column(style="dim", width=9)
    g.add_column()
    g.add_row("cores", str(os.cpu_count() or "?"))
    g.add_row("load", " ".join(load))
    g.add_row("mem", f"{avail:.1f}G / {total:.1f}G")
    return Panel(g, title="system", title_align="left", border_style="dim")


def log_panel(offset: int) -> Panel:
    lines = tail_log(60)
    if not lines:
        return Panel(Text("no log yet", style="dim italic"), title="log",
                     title_align="left", border_style="dim")
    n = 8
    end = max(n, len(lines) - offset)
    shown = lines[max(0, end - n):end]
    return Panel(Text("\n".join(shown), style="dim"),
                 title=f"log  (+{offset})", title_align="left",
                 border_style="dim")


def build(offset: int) -> Layout:
    L = Layout()
    L.split_column(
        Layout(head(), name="head", size=3),
        Layout(progress(), name="prog", size=6),
        Layout(name="mid", ratio=3, minimum_size=10),
        Layout(env_panel(), name="low", size=3),
        Layout(name="foot", ratio=2, minimum_size=8),
    )
    L["mid"].split_row(
        Layout(reverse_panel(), name="rev", ratio=3),
        Layout(name="right", ratio=2),
    )
    L["right"].split_column(
        Layout(stages(), size=8),
        Layout(process_panel(), size=6),
        Layout(system_panel(), minimum_size=5),
    )
    L["foot"].update(log_panel(offset))
    return L


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--refresh", type=float, default=1.0)
    args = ap.parse_args()

    console = Console()
    if args.once:
        console.print(build(0))
        return 0

    paused, offset = False, 0
    with Live(build(0), console=console, screen=True,
              refresh_per_second=4) as live:
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = None
        try:
            if sys.stdin.isatty():
                old = termios.tcgetattr(fd)
                tty.setcbreak(fd)
        except Exception:
            old = None
        try:
            while True:
                if sys.stdin.isatty():
                    import select
                    r, _, _ = select.select([sys.stdin], [], [], args.refresh)
                    if r:
                        ch = sys.stdin.read(1)
                        if ch in "qQ":
                            break
                        if ch in "pP":
                            paused = not paused
                        elif ch == "+":
                            offset = min(offset + 2, 50)
                        elif ch == "-":
                            offset = max(0, offset - 2)
                else:
                    time.sleep(args.refresh)
                if not paused:
                    live.update(build(offset))
        except KeyboardInterrupt:
            pass
        finally:
            if old is not None:
                try:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old)
                except Exception:
                    pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
