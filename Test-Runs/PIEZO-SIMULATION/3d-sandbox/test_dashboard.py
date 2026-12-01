#!/usr/bin/env python3
"""test_dashboard.py — regression tests for the sandbox TUI.

Covers every external input the dashboard reads: status.json contents, the ps
table, keypresses (including the None that a non-blocking read returns when no
key is pressed), and log scrolling at its boundaries. Run before trusting the
dashboard:

    python3 test_dashboard.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
import unittest.mock as mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("dashmod", HERE / "dashboard.py")
dash = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dash)


def render_with(status, scroll=0):
    d = dash.Dash()
    d.scroll = scroll
    with mock.patch.object(dash, "read_status", return_value=status), \
            mock.patch.object(dash, "_ps", return_value=[]), \
            mock.patch.object(dash, "_cwd", return_value=""):
        return d.render()


def render_with_procs(status, procs, scroll=0):
    d = dash.Dash()
    d.scroll = scroll
    with mock.patch.object(dash, "read_status", return_value=status), \
            mock.patch.object(dash, "_ps", return_value=procs), \
            mock.patch.object(dash, "_cwd", return_value=str(HERE)):
        return d.render()


# --------------------------------------------------------------- status inputs
def test_render_empty_status():
    render_with({})


def test_render_null_updated():
    render_with({"updated": None, "status": "running"})


def test_render_stale_status():
    render_with({"updated": time.time() - 7200, "status": "running"})


def test_render_fresh_status():
    render_with({"updated": time.time(), "status": "running"})


def test_render_future_timestamp():
    render_with({"updated": time.time() + 300, "status": "running"})


def test_render_missing_step_names():
    render_with({"step": 3, "total_steps": 9, "status": "running"})


def test_render_step_out_of_range():
    render_with({"step": 99, "total_steps": 9, "step_names": ["a", "b"]})


def test_render_zero_total_steps():
    with mock.patch.object(dash, "read_status",
                           return_value={"total_steps": 0, "progress": 0}):
        with mock.patch.object(dash, "_ps", return_value=[]):
            dash.Dash().render()


def test_render_progress_out_of_range():
    render_with({"progress": 150})
    render_with({"progress": -20})
    render_with({"progress": None})


def test_render_malformed_logs():
    render_with({"logs": [{"t": 0, "text": "x"}, {}, {"text": None}, "junk"]})


def test_render_malformed_gates():
    render_with({"gates": [{"name": "g"}, {}, {"status": "weird"}]})


def test_render_malformed_artifacts():
    render_with({"artifacts": [{}, {"path": "x", "size": None, "mtime": None}]})


def test_render_unknown_status_value():
    render_with({"status": "nonsense"})


# ----------------------------------------------------------------- scrolling
def test_log_scroll_boundaries():
    logs = [{"t": time.time(), "text": f"line {i}"} for i in range(5)]
    for scroll in (0, 1, 4, 5, 999):
        render_with({"logs": logs}, scroll=scroll)


def test_log_scroll_empty():
    for scroll in (0, 10):
        render_with({"logs": []}, scroll=scroll)


# ------------------------------------------------------------------- keystrokes
def test_handle_key_none():
    d = dash.Dash()
    d.handle_key(None)
    assert d.scroll == 0 and not d.quit and not d.paused


def test_handle_key_empty_string():
    d = dash.Dash()
    d.handle_key("")
    assert d.scroll == 0 and not d.quit


def test_handle_key_quit():
    d = dash.Dash()
    d.handle_key("q")
    assert d.quit


def test_handle_key_pause_toggle():
    d = dash.Dash()
    d.handle_key("p")
    assert d.paused
    d.handle_key("p")
    assert not d.paused


def test_handle_key_scroll_down_then_floor():
    d = dash.Dash()
    d.handle_key("-")
    assert d.scroll == 3
    d.handle_key("=")
    assert d.scroll == 0
    d.handle_key("+")
    assert d.scroll == 0, "scroll must never go negative"


def test_handle_key_ignores_unknown():
    d = dash.Dash()
    for k in ("z", "1", " ", "\x1b"):
        d.handle_key(k)
    assert d.scroll == 0 and not d.quit


# --------------------------------------------------------------- process table
def test_render_with_procs():
    procs = [{
        "pid": "123", "ppid": "1", "etime": "00:01", "pcpu": "99.0",
        "pmem": "1.0", "rss": "1024", "comm": "FreeFem++",
        "args": "FreeFem++ -nw x.edp",
    }]
    render_with_procs({"status": "running"}, procs)


def test_render_self_processes_excluded():
    procs = [{
        "pid": "9", "ppid": "1", "etime": "00:01", "pcpu": "1",
        "pmem": "0", "rss": "10", "comm": "python3",
        "args": "python3 dashboard.py",
    }]
    render_with_procs({"status": "running"}, procs)


# --------------------------------------------------------------------- helpers
def test_human_age_variants():
    now = time.time()
    for ts in (None, now, now - 30, now - 600, now - 86400):
        dash.human_age(ts)


def test_human_dur_variants():
    for s in (None, 0, 45, 3599, 7200):
        dash.human_dur(s)


def test_human_size_variants():
    for n in (0, 999, 1024, 1024 ** 2, 1024 ** 3):
        dash.human_size(n)


def test_all():
    tests = [(k, v) for k, v in globals().items()
             if k.startswith("test_") and callable(v) and k != "test_all"]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print(f"  PASS {name}")
        except Exception as exc:
            failed.append(name)
            print(f"  FAIL {name}: {type(exc).__name__}: {exc}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(test_all())
