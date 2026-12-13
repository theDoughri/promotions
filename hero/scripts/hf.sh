#!/usr/bin/env bash
# HyperFrames CLI, telemetry off: scripts/hf.sh <command> [args]
# Uses the Claude plugin's pinned launcher when present, else the pinned package.
cd "${HF_PROJECT:-$(dirname "$0")/..}"
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
launcher=$(ls -d "$HOME"/.claude/plugins/cache/hyperframes/hyperframes/*/skills/hyperframes/scripts/plugin-cli.mjs 2>/dev/null | tail -1)
if [ -n "$launcher" ]; then exec node "$launcher" "$@"; fi
exec npx --yes hyperframes@0.10.15 "$@"
