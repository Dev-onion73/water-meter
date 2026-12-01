#!/usr/bin/env bash
# Campaign dashboard: mesh builds, queue, and the 865/433 metal-lid solves.
ROOT=/run/media/Monke/SN_data/Projects/water-meter/Test-Runs

while true; do
    clear
    printf 'Metal-Lid campaign — %s\n\n' "$(date -Is)"

    echo "=== MESH BUILDS (42 cases per band) ==="
    for band in 433 865; do
        dir="$ROOT/Metal-Lid-$band"
        n=$(find "$dir/coarse" -name '*.msh' 2>/dev/null | wc -l)
        if [ -f "$dir/MESH_BUILD_DONE" ]; then
            state="DONE $(cat "$dir/MESH_BUILD_SUMMARY.txt" 2>/dev/null)"
        else
            state="building"
        fi
        printf '%-4s %2d/42  %s\n' "$band" "$n" "$state"
        tail -1 "$dir/mesh-build.log" 2>/dev/null | sed 's/^/       /'
    done

    echo
    echo "=== QUEUE ==="
    tail -5 "$ROOT/Metal-Lid-queue.log" 2>/dev/null

    for band in 865 433; do
        echo
        echo "=== SOLVE $band ==="
        progress="$ROOT/Metal-Lid-$band/res-subset/PROGRESS.md"
        if [ -f "$progress" ]; then
            sed -n '1,10p' "$progress"
        else
            echo "not started"
        fi
    done

    echo
    echo "(refreshes every 5 s)"
    sleep 5
done
