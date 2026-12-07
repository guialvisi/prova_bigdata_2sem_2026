#!/usr/bin/env bash
set -euo pipefail

DIRETORIO_PROJETO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

exec python3 "$DIRETORIO_PROJETO/src/cli.py" "$@"