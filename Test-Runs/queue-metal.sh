#!/usr/bin/env bash
# Wait for both metal-lid mesh builds, then run 865 first and 433 second.
set -uo pipefail

R865=/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Metal-Lid-865
R433=/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Metal-Lid-433
LOG=/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Metal-Lid-queue.log

log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$LOG"; }

log "QUEUED waiting for both mesh builds"
while [ ! -f "$R865/MESH_BUILD_DONE" ] || [ ! -f "$R433/MESH_BUILD_DONE" ]; do
    sleep 30
done
log "mesh builds finished"
cat "$R865/MESH_BUILD_SUMMARY.txt" 2>/dev/null | tee -a "$LOG"
cat "$R433/MESH_BUILD_SUMMARY.txt" 2>/dev/null | tee -a "$LOG"

if command -v xterm >/dev/null 2>&1; then
    nohup xterm -display :0 -fa "Noto Sans Mono" -fs 10 \
        -title "Metal-Lid-865 progress" -geometry 180x50 \
        -e bash "$R865/res-subset/watch_progress.sh" > "$R865/res-subset/logs/xterm.out" 2>&1 &
fi
log "starting Metal-Lid-865"
bash "$R865/run-subset.sh"

if command -v xterm >/dev/null 2>&1; then
    nohup xterm -display :0 -fa "Noto Sans Mono" -fs 10 \
        -title "Metal-Lid-433 progress" -geometry 180x50 \
        -e bash "$R433/res-subset/watch_progress.sh" > "$R433/res-subset/logs/xterm.out" 2>&1 &
fi
log "starting Metal-Lid-433"
bash "$R433/run-subset.sh"
log "COMPLETE Metal-Lid campaign"
