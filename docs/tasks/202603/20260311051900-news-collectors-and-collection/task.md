# Fase 4 — Coleta de notícias (scrapers/APIs)

**Data:** 2026-03-11  
**Referência:** `docs/plans/20260311-startup/plan.md`, Fase 4

## Descrição

Implementação completa do sistema de coleta de notícias por tema, com coletores para Google (via RSS), Facebook (Graph API) e Twitter/X (API v2).

### Decisões de implementação

- **Google:** como a Custom Search API ainda não está funcionando, o coletor usa o feed RSS público do Google News (`news.google.com/rss/search`). Não requer credenciais.
- **Facebook:** usa a Graph API v21.0 com App Access Token (variável `FACEBOOK_ACCESS_TOKEN`). Busca páginas relacionadas ao tema e obtém posts recentes.
- **Twitter/X:** usa a API v2 endpoint `tweets/search/recent` com Bearer Token (`TWITTER_BEARER_TOKEN`). Busca tweets recentes (últimos 7 dias).
- Credenciais de Facebook e Twitter foram testadas e estão funcionando via `.env`.

### Arquitetura

- **Interface abstrata** `NewsCollector` (ABC) com método `collect(query, max_results)` retornando `list[CollectedItem]`.
- **Registry/factory** que mapeia `channel_type` → instância concreta do coletor.
- Cada coletor trata seus erros internamente (logging + retorno vazio), sem interromper a coleta dos demais canais.

## Arquivos criados

- `backend/app/services/__init__.py`
- `backend/app/services/collectors/__init__.py`
- `backend/app/services/collectors/base.py` — ABC `NewsCollector` + dataclass `CollectedItem`
- `backend/app/services/collectors/google.py` — coletor Google News RSS
- `backend/app/services/collectors/facebook.py` — coletor Facebook Graph API
- `backend/app/services/collectors/twitter.py` — coletor Twitter/X API v2
- `backend/app/services/collectors/registry.py` — factory `get_collector(channel_type)`
- `backend/app/models/news_item.py` — modelo SQLAlchemy `NewsItem`
- `backend/app/schemas/news_item.py` — schema Pydantic `NewsItemRead`
- `backend/alembic/versions/a1b2c3d4e5f6_add_news_items.py` — migration para tabela `news_items`
- `backend/tests/test_collectors.py` — 15 testes (unitários + integração)

## Arquivos modificados

- `backend/app/api/themes.py` — adicionados endpoints `POST /themes/{id}/collect` e `GET /themes/{id}/news`
- `backend/app/models/theme.py` — adicionado relacionamento `news_items`
- `backend/alembic/env.py` — import do modelo `NewsItem`
- `backend/requirements.txt` — adicionado `feedparser>=6.0,<7`
- `docker/docker-compose.yml` — adicionado `env_file: ../.env` ao serviço backend

## Endpoints adicionados

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/themes/{id}/collect` | Dispara coleta de notícias para todos os canais ativos associados ao tema |
| GET | `/themes/{id}/news` | Lista todas as notícias coletadas para o tema, ordenadas por data de coleta |

## Testes

47 testes passando (15 novos em `test_collectors.py` + 32 existentes).

Testes incluem:
- Unitários para cada coletor (com mocks de feedparser/httpx)
- Testes de borda (sem token, feed vazio, erro de API)
- Integração do endpoint `/collect` (com mock dos coletores)
- Integração do endpoint `/news` (listagem)
