#!/usr/bin/env bash
# Invoca o Cursor Agent CLI (binário "agent") com workspace em p01 e auto-aprovação (-f).
# Uso: ./tooling/agent-run.sh [prompt ou argumentos adicionais]
# Ex.: ./tooling/agent-run.sh
#      ./tooling/agent-run.sh "implementar endpoint de health e rodar make test"

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

exec agent -f --workspace "$REPO_ROOT" "$@"
