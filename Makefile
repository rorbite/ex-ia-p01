# p01 — Tooling e Makefile para iterações via Cursor Agent CLI
# Raiz do projeto: este diretório (p01). O agente deve usar make ou agent --workspace $(PWD) ... com -f.
# Uso: make help | make agent-run [PROMPT="..."] | make agent-task TASK="..."

.PHONY: help agent-run agent-task build test docker-up docker-down lint

help:
	@echo "p01 — iterações via Cursor Agent CLI"
	@echo ""
	@echo "Raiz do projeto: $(CURDIR). Para o agente: use 'make agent-run' ou 'agent --workspace $(CURDIR) ...' com -f."
	@echo ""
	@echo "Alvos:"
	@echo "  make help         — este texto"
	@echo "  make agent-run    — agente interativo (workspace=p01, auto-aprovação). Opcional: PROMPT=\"...\""
	@echo "  make agent-task   — tarefa única não interativa. Obrigatório: TASK=\"...\""
	@echo "  make build        — (placeholder) build do backend/frontend"
	@echo "  make test         — (placeholder) testes"
	@echo "  make docker-up    — (placeholder) sobe ambiente Docker"
	@echo "  make docker-down  — (placeholder) derruba ambiente Docker"
	@echo "  make lint         — (placeholder) lint"

agent-run:
	./tooling/agent-run.sh $(PROMPT)

agent-task:
ifndef TASK
	$(error TASK= é obrigatório. Ex.: make agent-task TASK="implementar X e rodar make test")
endif
	./tooling/agent-task.sh "$(TASK)"

build:
	@echo "not implemented"
	@exit 1

test:
	@echo "not implemented"
	@exit 1

docker-up:
	@echo "not implemented"
	@exit 1

docker-down:
	@echo "not implemented"
	@exit 1

lint:
	@echo "not implemented"
	@exit 1
