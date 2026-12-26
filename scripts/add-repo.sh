#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 DIRECTORY [--repo OWNER/REPO] [--output FILE] [--sign-key FILE] [--encrypt-to AGE_RECIPIENT]" >&2
  exit 2
fi
DIRECTORY="$1"; shift
exec python3 "$ROOT/scripts/content_registry.py" add "$DIRECTORY" "$@"
