# Fase 5 — Geração de resumos via LLM (OpenAI)

**Data:** 2026-03-11  
**Plano:** `docs/plans/20260311-startup/plan.md` — Fase 5

## Descrição

Implementação do subsistema de sumarização de notícias coletadas por tema, utilizando a API da OpenAI (modelo configurável via `OPENAI_MODEL` em `.env`, padrão `gpt-4o-mini`).

### O que foi feito

1. **Interface `Summarizer`** — classe abstrata base para qualquer backend de sumarização.
2. **`OpenAISummarizer`** — implementação concreta usando a API Chat Completions da OpenAI.
3. **Modelo `Summary`** — entidade no banco com texto do resumo, referência ao tema e tabela N:N com `NewsItem` (quais notícias geraram o resumo).
4. **Migration Alembic** — criação das tabelas `summaries` e `summary_news_items`.
5. **Endpoints**:
   - `POST /themes/{id}/summarize` — gera resumo a partir das notícias coletadas do tema.
   - `GET /themes/{id}/summaries` — lista resumos gerados para o tema.
6. **Testes** — 9 testes cobrindo interface abstrata, chamada à API (mock), endpoint de sumarização, listagem, erros e edge cases.

## Arquivos criados

- `backend/app/services/summarizer/__init__.py`
- `backend/app/services/summarizer/base.py`
- `backend/app/services/summarizer/llm.py`
- `backend/app/models/summary.py`
- `backend/app/schemas/summary.py`
- `backend/alembic/versions/b2c3d4e5f6a7_add_summaries.py`
- `backend/tests/test_summaries.py`

## Arquivos modificados

- `backend/requirements.txt` — adicionado `openai>=1.0,<2`
- `backend/app/models/theme.py` — adicionado relationship `summaries`
- `backend/app/api/themes.py` — adicionados endpoints de sumarização
- `backend/alembic/env.py` — importação do modelo `Summary`

## Critério de conclusão

Dado um tema com notícias coletadas, o sistema gera e armazena um resumo textual via OpenAI. Todos os 58 testes passam (incluindo 9 novos).
