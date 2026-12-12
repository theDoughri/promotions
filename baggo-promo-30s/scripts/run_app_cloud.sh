#!/usr/bin/env bash
# Build and run an ONLINE capture app on a simulator, against the DEV project
# only (the Share take, which needs two signed-in accounts):
#   scripts/run_app_cloud.sh <udid> <bridge-port>
# Sign in through the bridge (/signin) with a test account's temporary password.
# Never the prod flavor; refuses any defines file that does not name baggo_dev.
set -euo pipefail
cd "$(dirname "$0")/../../.."
DEFINES=apis/dart-defines.dev.json
grep -q '"FLAVOR": *"dev"' "$DEFINES" || { echo "not the dev defines" >&2; exit 1; }
grep -q 'tshtcryvqaoiquauxbmj' "$DEFINES" || { echo "defines do not name baggo_dev" >&2; exit 1; }
exec flutter run -d "${1:?simulator udid}" \
  -t promotions/baggo-promo-30s/scripts/capture_main.dart --flavor dev \
  --dart-define-from-file="$DEFINES" --dart-define=CAPTURE_ONLINE=true --dart-define=BRIDGE_PORT="${2:?bridge port}"
