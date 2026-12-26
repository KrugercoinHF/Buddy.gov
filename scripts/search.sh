#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 MANIFEST QUERY [QUERY ...]" >&2
  exit 2
fi
exec python3 "$ROOT/scripts/content_registry.py" search "$@"
