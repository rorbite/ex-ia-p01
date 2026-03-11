# Fase 3 — Canais de monitoramento (modelo extensível)

**Data:** 2026-03-11
**Plano:** `docs/plans/20260311-startup/plan.md` — Fase 3

## Descrição

Implementação do modelo `Channel` com CRUD completo, associação N:N com `Theme`, seed dos canais iniciais (Google, Facebook, Twitter) e testes abrangentes.

### Endpoints criados

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/channels` | Criar canal |
| GET | `/channels` | Listar canais |
| GET | `/channels/{id}` | Obter canal |
| PATCH | `/channels/{id}` | Atualizar canal (parcial) |
| POST | `/channels/seed` | Seed idempotente dos canais padrão |
| GET | `/channels/{id}/themes` | Listar IDs dos temas associados a um canal |
| GET | `/themes/{id}/channels` | Listar canais associados a um tema |
| POST | `/themes/{id}/channels/{channel_id}` | Associar canal a tema |
| DELETE | `/themes/{id}/channels/{channel_id}` | Desassociar canal de tema |

### Modelo Channel

- `id`, `name` (unique), `channel_type`, `config` (JSON), `active` (bool), `created_at`, `updated_at`

### Tabela de associação

- `theme_channels` (theme_id, channel_id) com CASCADE em ambas as FKs

### Testes

- 21 testes novos em `test_channels.py` cobrindo CRUD, seed idempotente, associações N:N e cascade ao deletar tema
- Total: 32 testes passando (11 existentes + 21 novos)

## Arquivos criados

- `backend/app/models/channel.py`
- `backend/app/schemas/channel.py`
- `backend/app/api/channels.py`
- `backend/alembic/versions/7967206247e0_add_channels_and_theme_channels.py`
- `backend/tests/test_channels.py`

## Arquivos modificados

- `backend/app/models/theme.py` — adicionado relationship `channels` (back_populates)
- `backend/app/api/themes.py` — adicionados endpoints de associação N:N
- `backend/app/main.py` — incluído `channels_router`
- `backend/alembic/env.py` — registrado modelo `Channel` para autogenerate
