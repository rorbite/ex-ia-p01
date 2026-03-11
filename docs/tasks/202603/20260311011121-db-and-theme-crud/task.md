# Fase 2 — Banco de dados e CRUD de Temas

**Data:** 2026-03-11
**Plano:** `docs/plans/20260311-startup/plan.md` — Fase 2

## Descrição

Adicionou PostgreSQL ao ambiente Docker, configurou SQLAlchemy + Alembic para migrations, implementou o modelo `Theme` e o CRUD completo (criar, listar, buscar por ID e remover temas) via API REST. Testes unitários com SQLite in-memory cobrem todos os endpoints.

## Critério de conclusão (do plano)

> Via API é possível criar, listar e remover temas, com dados persistidos no PostgreSQL.

**Status:** ✅ concluído — 11 testes passando, endpoints funcionais.

## Arquivos criados

- `backend/app/__init__.py`
- `backend/app/api/__init__.py`
- `backend/app/api/themes.py` — rotas CRUD de temas
- `backend/app/models/__init__.py`
- `backend/app/models/theme.py` — modelo SQLAlchemy `Theme`
- `backend/app/schemas/__init__.py`
- `backend/app/schemas/theme.py` — schemas Pydantic `ThemeCreate`, `ThemeRead`
- `backend/app/services/__init__.py`
- `backend/app/database.py` — engine, session, `Base`, `get_db`
- `backend/alembic/` — configuração Alembic
- `backend/alembic/versions/c52d63006d75_create_themes_table.py` — migration inicial
- `backend/tests/__init__.py`
- `backend/tests/conftest.py` — fixtures de teste (SQLite in-memory, TestClient)
- `backend/tests/test_themes.py` — 9 testes do CRUD de temas

## Arquivos modificados

- `backend/requirements.txt` — adicionado `psycopg2-binary`
- `backend/app/main.py` — registrado router de temas, lifespan com `create_all`
- `backend/tests/test_health.py` — refatorado para usar fixture `client` do conftest
- `backend/alembic.ini` — URL do banco configurada
- `backend/alembic/env.py` — importa metadata do app para autogenerate

## Arquivos excluídos

Nenhum.
