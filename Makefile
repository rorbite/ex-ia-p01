COMPOSE := docker compose -f docker/docker-compose.yml

.PHONY: help agent-run agent-task build test test-e2e docker-up docker-down lint facebook-token test-facebook test-twitter test-google

help:
	@echo "p01 — iterações via Cursor Agent CLI"
	@echo ""
	@echo "Alvos:"
	@echo "  make help           — este texto"
	@echo "  make agent-run      — agente interativo (workspace=p01, auto-aprovação)"
	@echo "  make agent-task     — tarefa única não interativa. TASK=\"...\""
	@echo "  make build          — build das imagens Docker"
	@echo "  make test           — roda pytest no container do backend"
	@echo "  make docker-up      — sobe ambiente Docker (backend + frontend + db)"
	@echo "  make docker-down    — derruba ambiente Docker"
	@echo "  make facebook-token — gera Facebook App Access Token e grava em .env"
	@echo "  make test-facebook  — testa acesso à Facebook Graph API (.env)"
	@echo "  make test-twitter   — testa acesso à Twitter/X API v2 (.env)"
	@echo "  make test-google    — testa acesso à Google Custom Search API (.env)"
	@echo "  make test-e2e       — roda testes E2E (Cypress) em containers"
	@echo "  make lint           — lint backend (ruff) + frontend (eslint)"

agent-run:
	./tooling/agent-run.sh $(PROMPT)

agent-task:
ifndef TASK
	$(error TASK= é obrigatório. Ex.: make agent-task TASK="implementar X e rodar make test")
endif
	./tooling/agent-task.sh "$(TASK)"

build:
	$(COMPOSE) build

test:
	$(COMPOSE) run --rm --no-deps backend pytest -v

test-e2e:
	@$(COMPOSE) --profile e2e down -v 2>/dev/null || true
	$(COMPOSE) --profile e2e up --build --abort-on-container-exit --exit-code-from cypress; \
	status=$$?; \
	$(COMPOSE) --profile e2e down -v; \
	exit $$status

docker-up:
	$(COMPOSE) up -d --build

docker-down:
	$(COMPOSE) down

facebook-token:
	python3 tooling/get_facebook_token.py

test-facebook:
	python3 tooling/test_facebook_api.py

test-twitter:
	python3 tooling/test_twitter_api.py

test-google:
	python3 tooling/test_google_api.py

lint:
	$(COMPOSE) run --rm --no-deps backend ruff check app/
	cd frontend && npx eslint .
