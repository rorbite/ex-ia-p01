#!/usr/bin/env bash
# Tarefa única não interativa: invoca o Cursor Agent CLI com -f (auto-aprovação) e -p (output em texto).
# Uso: ./tooling/agent-task.sh "descrição da tarefa"
# Ex.: ./tooling/agent-task.sh "implementar endpoint X e rodar make test"

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if [[ $# -eq 0 ]]; then
  echo "Uso: $0 \"descrição da tarefa\"" >&2
  exit 1
fi

exec agent -f -p --workspace "$REPO_ROOT" "$@"
