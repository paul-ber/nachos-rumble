#!/usr/bin/env bash
set -euo pipefail

# Deterministic macOS Blender 5.x orchestrator for Map 3: El Barco Dorado.
# Usage: ./run_all.sh --gate 0|1|2|3

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLENDER_BIN="${BLENDER_BIN:-blender}"
GATE="3"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --gate)
      GATE="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

run_blender() {
  "$BLENDER_BIN" --background --factory-startup --python-exit-code 1 -P "$@"
}

case "$GATE" in
  0)
    run_blender "$SCRIPT_DIR/wp0_materials.py"
    ;;
  1)
    run_blender "$SCRIPT_DIR/wp1_props.py" -- --pilot-only
    ;;
  2)
    run_blender "$SCRIPT_DIR/wp1_props.py"
    run_blender "$SCRIPT_DIR/wp2_hull_decks.py"
    run_blender "$SCRIPT_DIR/wp6_assemble_and_render.py" -- --gate 2
    ;;
  3)
    # Run WP3, WP4, and WP5 concurrently in 3 isolated headless Blender processes
    run_blender "$SCRIPT_DIR/wp3_superstructure.py" &
    pid_wp3=$!
    run_blender "$SCRIPT_DIR/wp4_engine_room.py" &
    pid_wp4=$!
    run_blender "$SCRIPT_DIR/wp5_backdrop.py" &
    pid_wp5=$!

    fail=0
    wait "$pid_wp3" || fail=1
    wait "$pid_wp4" || fail=1
    wait "$pid_wp5" || fail=1
    if [[ "$fail" -ne 0 ]]; then
      echo "ERROR: One or more parallel Gate 3 work packages failed." >&2
      exit 2
    fi

    run_blender "$SCRIPT_DIR/wp6_assemble_and_render.py" -- --gate 3
    ;;
  *)
    echo "Unsupported gate '$GATE' (expected 0, 1, 2, or 3)." >&2
    exit 1
    ;;
esac
