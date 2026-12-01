#!/usr/bin/env bash
# isolate.sh — run a command in the sandbox with pinned CPU and a concurrency cap.
#
# The parent directory has another agent solving with FreeFEM. This wrapper:
#   1. confines the sandbox to cores 8-11 so the other agent keeps 0-7;
#   2. refuses to start when >= MAX_SOLVERS sandbox solvers are already live;
#   3. keeps everything inside this directory.
#
# Usage:  ./isolate.sh "cd mesh && FreeFem++ -nw disc3d.edp"
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CORES="${SANDBOX_CORES:-8-11}"
MAX_SOLVERS="${SANDBOX_MAX_SOLVERS:-2}"
DISTRO="${SANDBOX_DISTRO:-debian-workstation}"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 \"<command>\"" >&2
  exit 2
fi

# Count only solvers whose cwd is inside this sandbox.
live=0
for pid in $(pgrep -x FreeFem++ 2>/dev/null || true); do
  cwd=$(readlink "/proc/$pid/cwd" 2>/dev/null || echo "")
  if [[ "$cwd" == "$HERE"* ]]; then
    live=$((live + 1))
  fi
done

if (( live >= MAX_SOLVERS )); then
  echo "isolate: refusing to start, $live sandbox solvers already running (max $MAX_SOLVERS)" >&2
  exit 3
fi

echo "isolate: cores=$CORES live_solvers=$live cmd=$*" >&2

# The distrobox shares the host cwd; taskset pins the whole tree.
exec taskset -c "$CORES" distrobox enter "$DISTRO" -- bash -lc "cd '$HERE' && $*"
