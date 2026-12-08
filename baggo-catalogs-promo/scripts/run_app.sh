#!/usr/bin/env bash
# Build and run the capture app on a simulator: scripts/run_app.sh <udid>
# Local-only: the Supabase URL is deliberately unusable. Never the prod flavor.
set -euo pipefail
cd "$(dirname "$0")/../../.."
exec flutter run -d "${1:?simulator udid}" \
  -t promotions/baggo-catalogs-promo/scripts/capture_main.dart --flavor dev \
  --dart-define=FLAVOR=dev --dart-define=SUPABASE_URL=https://promo.invalid \
  --dart-define=SUPABASE_ANON_KEY=none
