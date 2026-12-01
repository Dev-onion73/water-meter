#!/usr/bin/env bash
# TUI dashboard for the three active jobs: 865 metal, 433 metal, archive.
ROOT=/run/media/Monke/SN_data/Projects/water-meter/Test-Runs
W=30

bar() {
    local pct=$1 fill empty
    fill=$((pct * W / 100))
    empty=$((W - fill))
    printf '['
    printf '%0.s#' $(seq 1 "$fill") 2>/dev/null
    printf '%0.s-' $(seq 1 "$empty") 2>/dev/null
    printf '] %3d%%' "$pct"
}

fmt_eta() {
    local s=$1
    printf '%dh%02dm' $((s / 3600)) $(((s % 3600) / 60))
}

TOTAL=$(du -sb \
    "$ROOT/Full-Pit-Run-433/R1" \
    "$ROOT/Full-Pit-Run-433/R2-01" \
    "$ROOT/Full-Pit-Run-433/R2-04" \
    "$ROOT/Full-Pit-Run-433/A1" \
    "$ROOT/Full-Pit-Run-433/I1" 2>/dev/null | awk '{s+=$1} END {print s+0}')
[ "$TOTAL" -le 0 ] && TOTAL=90000000000
PREV_T=0
PREV_R=0

job_metal() {
    local band=$1 label=$2 typical=$3
    local p="$ROOT/Metal-Lid-$band/res-subset/PROGRESS.md"
    if [ ! -f "$p" ]; then printf '%-9s not started\n' "$label"; return; fi

    local line avgline planned ok failed pending eta current pct eta_sec
    line=$(grep -m1 '^\*\*Planned' "$p")
    planned=$(echo "$line" | sed -n 's/.*Planned:\*\* *\([0-9]*\).*/\1/p')
    ok=$(echo "$line" | sed -n 's/.*OK:\*\* *\([0-9]*\).*/\1/p')
    failed=$(echo "$line" | sed -n 's/.*Failed:\*\* *\([0-9]*\).*/\1/p')
    pending=$(echo "$line" | sed -n 's/.*Pending:\*\* *\([0-9]*\).*/\1/p')
    avgline=$(grep -m1 '^Average wall' "$p")
    eta=$(echo "$avgline" | sed -n 's/.*ETA: *\([^ ]*\).*/\1/p')
    current=$(grep -m1 '^\*\*Current' "$p" | sed -n 's/.*`\(.*\)`.*/\1/p')

    [ -z "$planned" ] && planned=42
    [ -z "$ok" ] && ok=0
    [ -z "$failed" ] && failed=0
    [ -z "$pending" ] && pending=$((planned - ok - failed))
    pct=0
    [ "$planned" -gt 0 ] && pct=$((ok * 100 / planned))

    if [ "$ok" -eq 0 ]; then
        eta_sec=$((pending * typical * 60))
        eta="est $(fmt_eta "$eta_sec")"
    fi

    printf '%-9s %s  %2d/%d OK  %d failed  ETA %s\n' \
        "$label" "$(bar "$pct")" "$ok" "$planned" "$failed" "$eta"
    [ -n "$current" ] && printf '          current: %s\n' "$current"
}

job_archive() {
    local tarpid rchar pct eta asize dt dr rate
    tarpid=$(pgrep -f 'tar -C .*Full-Pit-Run-433' | head -1)
    rchar=0
    if [ -n "$tarpid" ] && [ -r "/proc/$tarpid/io" ]; then
        rchar=$(awk '/^rchar:/ {print $2}' "/proc/$tarpid/io")
    fi
    pct=0
    [ "$TOTAL" -gt 0 ] && pct=$((rchar * 100 / TOTAL))
    [ "$pct" -gt 100 ] && pct=100
    eta="—"
    if [ "$PREV_T" -gt 0 ] && [ "$PREV_R" -gt 0 ] && [ "$rchar" -ge "$PREV_R" ]; then
        dt=$((NOW - PREV_T))
        dr=$((rchar - PREV_R))
        rate=0
        [ "$dt" -gt 0 ] && rate=$((dr / dt))
        [ "$rate" -gt 0 ] && eta=$(fmt_eta $(((TOTAL - rchar) / rate)))
    fi
    PREV_T=$NOW
    PREV_R=$rchar
    asize=$(stat -c %s "$ROOT/archive/Full-Pit-Run-433-original-2026-11-19.tar.xz" 2>/dev/null)
    [ -z "$asize" ] && asize=0
    printf 'archive   %s  src %5.1f/%.0f GB  ar %5.2f GB  ETA %s\n' \
        "$(bar "$pct")" \
        "$(awk -v b="$rchar" 'BEGIN{print b/1e9}')" \
        "$(awk -v b="$TOTAL" 'BEGIN{print b/1e9}')" \
        "$(awk -v b="$asize" 'BEGIN{print b/1e9}')" "$eta"
}

while true; do
    NOW=$(date +%s)
    clear
    printf 'Campaign TUI — 3 jobs — %s\n' "$(date -Is)"
    printf '%s\n' "------------------------------------------------------------"
    df -h /run/media/Monke/SN_data | tail -1 | awk '{printf "disk: %s free of %s (%s used)\n", $4, $2, $5}'
    free -h | awk '/^Mem:/ {printf "mem: %s available of %s\n", $7, $2}'
    printf '%s\n' "------------------------------------------------------------"
    job_metal 865 "865 metal" 14
    echo
    job_metal 433 "433 metal" 27
    echo
    job_archive
    printf '%s\n' "------------------------------------------------------------"
    echo "refreshes every 5 s"
    sleep 5
done
