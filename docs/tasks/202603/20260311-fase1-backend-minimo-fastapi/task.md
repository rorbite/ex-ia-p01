# Fase 1 — Backend mínimo (FastAPI)

**Data:** 2026-03-11  
**Plano:** `docs/plans/20260311-startup/plan.md`

## Descrição

Implementação do backend mínimo com FastAPI, incluindo endpoint `/health`, Dockerfile, integração com Docker Compose e testes unitários.

## Tarefas realizadas

| # | Tarefa | Status |
|---|--------|--------|
| 1.1 | Criar `requirements.txt` com dependências reais | Concluído |
| 1.2 | Implementar endpoint `GET /health` | Concluído |
| 1.3 | Criar `Dockerfile` do backend | Concluído |
| 1.4 | Atualizar `docker-compose.yml` para subir o backend | Concluído |
| 1.5 | Atualizar Makefile: `build`, `docker-up`, `docker-down` funcionais | Concluído |
| 1.6 | Escrever teste unitário para `/health` | Concluído |
| 1.7 | Atualizar Makefile: `make test` roda pytest no container | Concluído |

## Critérios de conclusão verificados

- `make docker-up` sobe o backend (e db) com sucesso
- `curl localhost:8000/health` retorna `{"status":"ok"}` (HTTP 200)
- `make test` executa 2 testes e todos passam

## Arquivos criados/modificados

### Modificados

- `backend/requirements.txt` — dependências reais (fastapi, uvicorn, pydantic, sqlalchemy, alembic, httpx, pytest, pytest-asyncio)
- `backend/app/main.py` — entrypoint FastAPI com rota `/health`
- `backend/Dockerfile` — imagem Python 3.12-slim com uvicorn
- `docker/docker-compose.yml` — removido atributo `version` obsoleto; removido serviço `frontend` (ainda placeholder)
- `Makefile` — alvos `build`, `docker-up`, `docker-down`, `test` funcionais

### Criados

- `backend/tests/test_health.py` — testes unitários do endpoint `/health`
- `docs/tasks/202603/20260311-fase1-backend-minimo-fastapi/task.md` — esta documentação
