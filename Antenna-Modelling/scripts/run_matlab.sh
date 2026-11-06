#!/usr/bin/env bash
# Run MATLAB (installed inside the distrobox container) against this project.
#
#   ./scripts/run_matlab.sh probe_api
#   ./scripts/run_matlab.sh "run_candidate('A0')"
#
# Override with env vars: MATLAB_CONTAINER, PROJ_HOST, MATLAB_BIN.
set -euo pipefail

CONTAINER="${MATLAB_CONTAINER:-debian-workstation}"
PROJ_HOST="${PROJ_HOST:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
CACHE_FILE="${TMPDIR:-/tmp}/antenna-modelling-container-path.${CONTAINER}"

MATLAB_BIN="${MATLAB_BIN:-}"
if [ -z "$MATLAB_BIN" ]; then
    for candidate in /home/Monke/opt/MATLAB/R2026b/bin/matlab \
                     /home/Monke/opt/MATLAB/*/bin/matlab; do
        if [ -x "$candidate" ]; then
            MATLAB_BIN="$candidate"
            break
        fi
    done
fi
if [ -z "$MATLAB_BIN" ] || [ ! -x "$MATLAB_BIN" ]; then
    echo "error: MATLAB executable not found. Set MATLAB_BIN explicitly." >&2
    exit 1
fi

if [ "$#" -lt 1 ]; then
    echo "usage: $0 <matlab-script-or-expression>" >&2
    exit 2
fi
MATLAB_CMD="$*"

resolve_container_path() {
    if [ -f "$CACHE_FILE" ]; then
        local cached
        cached="$(cat "$CACHE_FILE")"
        if [ -n "$cached" ]; then
            printf '%s\n' "$cached"
            return 0
        fi
    fi

    local candidate
    for candidate in "$PROJ_HOST" "/run/host${PROJ_HOST}" "/var/run/host${PROJ_HOST}"; do
        if distrobox enter "$CONTAINER" -- test -f "${candidate}/scripts/run_matlab.sh" >/dev/null 2>&1; then
            printf '%s\n' "$candidate" > "$CACHE_FILE"
            printf '%s\n' "$candidate"
            return 0
        fi
    done
    return 1
}

if ! PROJ_IN="$(resolve_container_path)"; then
    echo "error: could not locate the project inside container '${CONTAINER}'." >&2
    echo "       tried: ${PROJ_HOST}, /run/host${PROJ_HOST}, /var/run/host${PROJ_HOST}" >&2
    exit 1
fi

echo "==> container: ${CONTAINER}"
echo "==> project:   ${PROJ_IN}"
echo "==> matlab:    ${MATLAB_BIN}"
echo "==> command:   ${MATLAB_CMD}"

exec distrobox enter "$CONTAINER" -- \
    "$MATLAB_BIN" -nodisplay -sd "$PROJ_IN" -batch "project_startup; ${MATLAB_CMD}"
