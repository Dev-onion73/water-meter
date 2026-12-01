#!/usr/bin/env python3
"""dashboard.py — granular TUI monitor for the 3D piezo sandbox agent.

Live, non-blocking view of:
  * overall progress bar + phase + step, with an ETA derived only from measured
    completed-step durations (shows "n/a" until a step has actually finished);
  * per-step table with elapsed/finished state;
  * credibility gates with pass/fail/pending and their measured value;
  * live solver processes owned by this sandbox (pid, cpu, rss, elapsed);
  * the parent agent's solvers, shown read-only and clearly labelled, so it is
    obvious the two runs are separate;
  * system load / memory / disk;
  * scrolling log tail with source tag;
  * artefact list with size and age.

Controls: q quit, p pause/resume auto-refresh, +/- scroll logs.

Usage:
  python3 dashboard.py            # auto refresh
  python3 dashboard.py --once     # render one frame and exit (piping/CI)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

from rich.align import Align
from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress_bar import ProgressBar
from rich.table import Table
from rich.text import Text

HERE = Path(__file__).resolve().parent
STATUS = HERE / "status.json"
SANDBOX = HERE
PARENT = HERE.parent

REFRESH = 1.0


# ---------------------------------------------------------------- data access
def read_status() -> dict:
    try:
        return json.loads(STATUS.read_text())
    except Exception:
        return {}


def human_age(ts: float | None) -> str:
    if not ts:
        return "—"
    d = time.time() - ts
    if d < 60:
        return f"{d:.0f}s"
    if d < 3600:
        return f"{d / 60:.0f}m {d % 60:.0f}s"
    return f"{d / 3600:.1f}h"


def human_dur(s: float | None) -> str:
    if s is None:
        return "n/a"
    s = int(s)
    if s < 60:
        return f"{s}s"
    if s < 3600:
        return f"{s // 60}m {s % 60:02d}s"
    return f"{s // 3600}h {(s % 3600) // 60:02d}m"


def human_size(n: int) -> str:
    for unit in ("B", "K", "M", "G"):
        if n < 1024:
            return f"{n:.0f}{unit}"
        n /= 1024
    return f"{n:.1f}T"


# ------------------------------------------------------------------ processes
def _ps() -> list[dict]:
    out = []
    try:
        r = subprocess.run(
            ["ps", "-eo", "pid,ppid,etime,pcpu,pmem,rss,comm,args", "--no-headers"],
            capture_output=True, text=True, timeout=5,
        )
    except Exception:
        return out
    for line in r.stdout.splitlines():
        parts = line.split(None, 7)
        if len(parts) < 8:
            continue
        pid, ppid, etime, pcpu, pmem, rss, comm, args = parts
        out.append({
            "pid": pid, "ppid": ppid, "etime": etime, "pcpu": pcpu,
            "pmem": pmem, "rss": rss, "comm": comm, "args": args,
        })
    return out


def _cwd(pid: str) -> str:
    try:
        return os.readlink(f"/proc/{pid}/cwd")
    except Exception:
        return ""


def solver_table() -> tuple[Table, Table]:
    """Two tables: sandbox solvers and parent solvers (read-only)."""
    mine = Table(expand=True, show_header=True, header_style="bold cyan",
                 box=None, pad_edge=False)
    mine.add_column("pid", width=8)
    mine.add_column("solver", width=18)
    mine.add_column("elapsed", width=10, justify="right")
    mine.add_column("cpu%", width=6, justify="right")
    mine.add_column("rss", width=8, justify="right")
    mine.add_column("cwd", overflow="fold")

    theirs = Table(expand=True, show_header=True, header_style="bold yellow",
                   box=None, pad_edge=False)
    theirs.add_column("pid", width=8)
    theirs.add_column("solver", width=18)
    theirs.add_column("elapsed", width=10, justify="right")
    theirs.add_column("cpu%", width=6, justify="right")
    theirs.add_column("rss", width=8, justify="right")
    theirs.add_column("cwd", overflow="fold")

    nmine = ntheirs = 0
    sb = str(SANDBOX)
    selftags = ("dashboard.py", "status.py", "ps -eo")
    for p in _ps():
        if not any(k in p["comm"] for k in ("FreeFem", "getdp", "Elmer", "matlab", "python3")):
            continue
        # the dashboard itself and any status.py call are not solver processes
        if any(t in p["args"] for t in selftags):
            continue
        cwd = _cwd(p["pid"])
        if not cwd:
            continue
        row = (p["pid"], p["comm"][:18], p["etime"],
               p["pcpu"], human_size(int(p["rss"]) * 1024), cwd)
        if cwd.startswith(sb):
            mine.add_row(*row)
            nmine += 1
        elif cwd.startswith(str(PARENT)):
            theirs.add_row(*row)
            ntheirs += 1

    if not nmine:
        mine.add_row("—", "[dim]idle[/]", "—", "—", "—", "[dim]no sandbox solver running[/]")
    if not ntheirs:
        theirs.add_row("—", "[dim]none[/]", "—", "—", "—", "[dim]parent agent idle[/]")
    return mine, theirs


def system_panel() -> Panel:
    try:
        load = os.getloadavg()
    except Exception:
        load = (0.0, 0.0, 0.0)
    try:
        mem = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":", 1)
            mem[k] = int(v.split()[0]) * 1024
        total = mem.get("MemTotal", 1)
        avail = mem.get("MemAvailable", 0)
        used_pct = 100 * (1 - avail / total)
        mem_s = f"{avail / 1e9:.1f}G avail / {total / 1e9:.0f}G"
    except Exception:
        used_pct, mem_s = 0.0, "?"
    try:
        st = os.statvfs(str(SANDBOX))
        free_g = st.f_bavail * st.f_frsize / 1e9
        disk_s = f"{free_g:.0f}G free"
    except Exception:
        disk_s = "?"

    cores = os.cpu_count() or 1
    t = Text()
    t.append(f"load  {load[0]:.2f} {load[1]:.2f} {load[2]:.2f}", style="bold")
    t.append(f"   /{cores} cores\n", style="dim")
    t.append(f"mem   {mem_s}", style="bold")
    t.append(f"   ({used_pct:.0f}% used)\n", style="dim")
    t.append(f"disk  {disk_s}", style="bold")
    return Panel(t, title="system", border_style="blue", padding=(0, 1))


# --------------------------------------------------------------------- render
class Dash:
    def __init__(self) -> None:
        self.scroll = 0
        self.paused = False
        self.last = time.time()
        self.quit = False

    def handle_key(self, k: str | None) -> None:
        """Apply one keypress. Tolerates None (no key ready) and empty strings."""
        if not k:
            return
        if k == "q":
            self.quit = True
        elif k == "p":
            self.paused = not self.paused
        elif k in "+=":
            self.scroll = max(0, self.scroll - 3)
        elif k in "-_":
            self.scroll += 3

    def header(self, d: dict) -> Panel:
        status = d.get("status", "idle")
        colour = {"running": "green", "idle": "dim", "blocked": "yellow",
                  "failed": "red", "done": "cyan"}.get(status, "white")
        step = d.get("step", 0)
        total = d.get("total_steps", 1)
        names = d.get("step_names") or []
        name = names[step - 1] if 0 < step <= len(names) else d.get("phase", "")

        age = time.time() - d.get("updated", 0) if d.get("updated") else None
        if age is None:
            hb_style, hb = "dim", "never"
        elif age < 120:
            hb_style, hb = "green", f"{age:.0f}s ago"
        elif age < 600:
            hb_style, hb = "yellow", f"{age / 60:.0f}m ago"
        else:
            hb_style, hb = "red", f"STALE {age / 60:.0f}m"

        t = Text()
        t.append("3D PIEZO SANDBOX", style="bold magenta")
        t.append("   isolated from parent agent\n", style="dim")
        t.append("status ", style="dim")
        t.append(status.upper(), style=f"bold {colour}")
        t.append("   heartbeat ", style="dim")
        t.append(hb, style=f"bold {hb_style}")
        t.append("   phase ", style="dim")
        t.append(f"{d.get('phase', '—')}\n", style="bold")
        t.append("step ", style="dim")
        t.append(f"{step}/{total}  ", style="bold")
        t.append(name or "—", style="dim")
        return Panel(t, border_style=colour, padding=(0, 1))

    def progress(self, d: dict) -> Panel:
        pct = float(d.get("progress", 0) or 0)
        bar = ProgressBar(total=100, completed=max(0, min(100, pct)),
                          width=None, complete_style="green", finished_style="bright_green")
        elapsed = time.time() - d.get("started", time.time())
        eta = d.get("eta_s")

        t = Text()
        t.append(f"{pct:5.1f}%", style="bold green")
        t.append("   elapsed ", style="dim")
        t.append(human_dur(elapsed), style="bold")
        t.append("   eta ", style="dim")
        if eta is None:
            t.append("n/a (no completed step yet)", style="dim italic")
        else:
            t.append(human_dur(eta), style="bold cyan")
            t.append(f"  → {datetime.fromtimestamp(time.time() + eta).strftime('%H:%M:%S')}",
                     style="dim")
        g = Group(Align.left(t), bar)
        return Panel(g, title="progress", border_style="green", padding=(0, 1))

    def steps(self, d: dict) -> Panel:
        names = d.get("step_names") or []
        steps = d.get("steps", {})
        cur = d.get("step", 0)
        tbl = Table(expand=True, box=None, pad_edge=False, show_header=True,
                    header_style="bold blue")
        tbl.add_column("#", width=3, justify="right")
        tbl.add_column("step", overflow="fold")
        tbl.add_column("state", width=10)
        tbl.add_column("took", width=9, justify="right")

        now = time.time()
        for i, nm in enumerate(names, start=1):
            rec = steps.get(str(i), {})
            if rec.get("finished"):
                state, style = "done", "green"
                took = human_dur(rec["finished"] - rec["started"])
            elif rec.get("started"):
                state, style = "running", "yellow"
                took = human_dur(now - rec["started"])
            elif i == cur:
                state, style = "current", "cyan"
                took = "—"
            else:
                state, style = "pending", "dim"
                took = "—"
            tbl.add_row(str(i), nm, Text(state, style=style), took)
        return Panel(tbl, title="steps", border_style="blue", padding=(0, 1))

    def gates(self, d: dict) -> Panel:
        tbl = Table(expand=True, box=None, pad_edge=False, show_header=True,
                    header_style="bold blue")
        tbl.add_column("gate", overflow="fold")
        tbl.add_column("value", width=16, justify="right")
        tbl.add_column("status", width=9)
        for g in d.get("gates", []):
            style = {"pass": "green", "fail": "red",
                     "running": "yellow"}.get(g.get("status", ""), "dim")
            tbl.add_row(g.get("name", "?"), str(g.get("value", "—")),
                        Text(g.get("status", "pending").upper(), style=f"bold {style}"))
        if not d.get("gates"):
            tbl.add_row("[dim]no gate reported yet[/]", "—", "")
        return Panel(tbl, title="credibility gates", border_style="magenta", padding=(0, 1))

    def artefacts(self, d: dict) -> Panel:
        tbl = Table(expand=True, box=None, pad_edge=False, show_header=True,
                    header_style="bold blue")
        tbl.add_column("file", overflow="fold")
        tbl.add_column("size", width=8, justify="right")
        tbl.add_column("age", width=7, justify="right")
        for a in (d.get("artifacts") or [])[-8:]:
            if not isinstance(a, dict):
                continue
            age = human_age(a.get("mtime")) if a.get("mtime") else "—"
            style = "" if a.get("exists") else "red"
            tbl.add_row(Text(str(a.get("path", "?")), style=style),
                        human_size(int(a.get("size") or 0)), age)
        if not d.get("artifacts"):
            tbl.add_row("[dim]none yet[/]", "—", "—")
        return Panel(tbl, title="artefacts", border_style="cyan", padding=(0, 1))

    def logs(self, d: dict, height: int = 14) -> Panel:
        logs = d.get("logs") or []
        hint = int(height * 1.6)
        window = logs[-hint:] if hint else logs
        scroll = max(0, min(self.scroll, max(0, len(window) - 1)))
        end = len(window) - scroll if scroll else len(window)
        lines = window[max(0, end - height):end]
        t = Text()
        for rec in lines:
            if not isinstance(rec, dict):
                t.append(f"{str(rec)}\n")
                continue
            ts = datetime.fromtimestamp(rec.get("t", 0) or 0).strftime("%H:%M:%S")
            t.append(f"{ts} ", style="dim")
            txt = str(rec.get("text", ""))
            style = ("red" if any(k in txt.lower() for k in ("fail", "error", "nan", "singular"))
                     else "yellow" if "warn" in txt.lower()
                     else "")
            t.append(txt + "\n", style=style)
        if not lines:
            t.append("no log entries", style="dim italic")
        title = f"agent log  ({len(logs)} entries, scroll={self.scroll})"
        return Panel(t, title=title, border_style="white", padding=(0, 1))

    def render(self) -> Layout:
        d = read_status()
        lay = Layout()
        lay.split_column(
            Layout(name="head", size=5),
            Layout(name="prog", size=4),
            Layout(name="body", ratio=1),
            Layout(name="foot", size=16),
        )
        lay["body"].split_row(
            Layout(name="left", ratio=3),
            Layout(name="right", ratio=2),
        )
        lay["left"].split_column(
            Layout(name="steps", ratio=3),
            Layout(name="gates", ratio=2),
        )
        lay["right"].split_column(
            Layout(name="sys", size=6),
            Layout(name="myproc", ratio=2),
            Layout(name="theirproc", ratio=2),
            Layout(name="artefacts", ratio=3),
        )
        lay["foot"].split_row(
            Layout(name="logs", ratio=3),
            Layout(name="helpbox", ratio=1),
        )

        mine, theirs = solver_table()
        lay["head"].update(self.header(d))
        lay["prog"].update(self.progress(d))
        lay["steps"].update(self.steps(d))
        lay["gates"].update(self.gates(d))
        lay["sys"].update(system_panel())
        lay["myproc"].update(Panel(mine, title="sandbox solvers (mine)",
                                   border_style="cyan", padding=(0, 1)))
        lay["theirproc"].update(Panel(theirs, title="parent agent solvers (read-only)",
                                      border_style="yellow", padding=(0, 1)))
        lay["artefacts"].update(self.artefacts(d))
        lay["logs"].update(self.logs(d))
        help_t = Text()
        help_t.append("q", style="bold")
        help_t.append("  quit\n", style="dim")
        help_t.append("p", style="bold")
        help_t.append("  pause\n", style="dim")
        help_t.append("+ / -", style="bold")
        help_t.append("  scroll logs\n\n", style="dim")
        help_t.append("heartbeat\n", style="bold")
        help_t.append(f"{human_age(d.get('updated'))}\n\n", style="dim")
        help_t.append("refresh\n", style="bold")
        help_t.append(f"{REFRESH:.0f}s", style="dim")
        lay["helpbox"].update(Panel(Align.center(help_t), title="keys",
                                    border_style="white", padding=(0, 1)))
        return lay


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--refresh", type=float, default=REFRESH)
    args = ap.parse_args()

    console = Console()
    dash = Dash()

    if args.once:
        console.print(dash.render())
        return

    def _keys():
        import select
        import sys
        if not sys.stdin.isatty():
            return None
        if not select.select([sys.stdin], [], [], 0)[0]:
            return None
        ch = sys.stdin.read(1)
        return ch

    import tty
    import termios
    old = None
    try:
        if os.isatty(0):
            old = termios.tcgetattr(0)
            tty.setcbreak(0)
        with Live(dash.render(), console=console, screen=True,
                  refresh_per_second=1 / max(0.2, args.refresh)) as live:
            while True:
                time.sleep(args.refresh)
                dash.handle_key(_keys())
                if dash.quit:
                    break
                if not dash.paused:
                    live.update(dash.render())
    finally:
        if old is not None:
            termios.tcsetattr(0, termios.TCSADRAIN, old)


if __name__ == "__main__":
    main()
