# Plano de startup — p01

**Data:** 2026-03-11
**Objetivo:** levar o projeto do estado atual (somente tooling) até um MVP funcional do sistema de monitoramento de notícias por tema.

---

## Estado atual

- Repositório contém apenas `Makefile`, scripts em `tooling/`, `readme.md` e `agents.md`.
- Nenhum código de aplicação, Dockerfile, ou estrutura de backend/frontend existe ainda.
- Os alvos `build`, `test`, `docker-up`, `docker-down` e `lint` são placeholders.

---

## Fases e tarefas

As tarefas estão organizadas em fases incrementais. Cada fase produz algo executável e testável antes de avançar.

### Fase 0 — Fundação: estrutura de diretórios e Git

| # | Tarefa | Entregável |
|---|--------|------------|
| 0.1 | Inicializar repositório Git com `.gitignore` adequado (Python, Node, Docker, IDE) | `.gitignore`, commit inicial |
| 0.2 | Criar estrutura de diretórios do projeto | `backend/`, `frontend/`, `docker/`, `docs/`, `tests/` |
| 0.3 | Criar `docker-compose.yml` base com serviços placeholder | `docker-compose.yml` |

**Estrutura proposta:**

```
p01/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           # entrypoint FastAPI
│   │   ├── api/              # rotas
│   │   ├── models/           # modelos de dados
│   │   ├── services/         # lógica de negócio
│   │   └── schemas/          # Pydantic schemas
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── next.config.js
│   └── Dockerfile
├── docker/
│   └── docker-compose.yml
├── docs/
│   ├── plans/
│   └── tasks/
├── tests/                    # testes integrados (e2e / Cypress)
├── tooling/
├── Makefile
└── readme.md
```

---

### Fase 1 — Backend mínimo (FastAPI)

| # | Tarefa | Entregável |
|---|--------|------------|
| 1.1 | Criar projeto Python com FastAPI, `requirements.txt` (fastapi, uvicorn, pydantic, sqlalchemy, alembic, httpx, pytest) | `backend/requirements.txt`, `backend/app/main.py` |
| 1.2 | Implementar endpoint `GET /health` | Rota funcionando |
| 1.3 | Criar `Dockerfile` do backend | `backend/Dockerfile` |
| 1.4 | Atualizar `docker-compose.yml` para subir o backend | Backend rodando em container |
| 1.5 | Atualizar Makefile: `make build`, `make docker-up`, `make docker-down` funcionais | Alvos reais |
| 1.6 | Escrever teste unitário para o `/health` | `backend/tests/test_health.py` |
| 1.7 | Atualizar Makefile: `make test` roda pytest no container | Alvo real |

**Critério de conclusão:** `make docker-up` sobe o backend, `curl localhost:8000/health` retorna 200, `make test` passa.

---

### Fase 2 — Banco de dados e CRUD de Temas

| # | Tarefa | Entregável |
|---|--------|------------|
| 2.1 | Adicionar PostgreSQL ao `docker-compose.yml` | Serviço `db` rodando |
| 2.2 | Configurar SQLAlchemy + Alembic com migration inicial | `backend/alembic/`, modelo `Theme` |
| 2.3 | Implementar CRUD de temas: `POST /themes`, `GET /themes`, `GET /themes/{id}`, `DELETE /themes/{id}` | Rotas funcionando |
| 2.4 | Schemas Pydantic para request/response de temas | `backend/app/schemas/theme.py` |
| 2.5 | Testes unitários e de integração do CRUD | `backend/tests/test_themes.py` |

**Critério de conclusão:** via API é possível criar, listar e remover temas, com dados persistidos no PostgreSQL.

---

### Fase 3 — Canais de monitoramento (modelo extensível)

| # | Tarefa | Entregável |
|---|--------|------------|
| 3.1 | Modelar entidade `Channel` (nome, tipo, configuração, ativo) e migration | Modelo + migration |
| 3.2 | CRUD de canais: `POST /channels`, `GET /channels`, `PATCH /channels/{id}` | Rotas funcionando |
| 3.3 | Associar canais a temas (N:N) | Tabela de associação, endpoints |
| 3.4 | Seed dos canais iniciais: Google, Facebook, Twitter | Script ou migration de dados |
| 3.5 | Testes | Cobertura do CRUD e associações |

**Critério de conclusão:** canais cadastrados, associáveis a temas, com possibilidade de adicionar novos canais no futuro.

---

### Fase 4 — Coleta de notícias (scrapers/APIs)

| # | Tarefa | Entregável |
|---|--------|------------|
| 4.1 | Definir interface abstrata `NewsCollector` (protocolo/ABC) | `backend/app/services/collectors/base.py` |
| 4.2 | Implementar coletor Google (Google News RSS ou Custom Search API) | `collectors/google.py` |
| 4.3 | Implementar coletor Facebook (Graph API ou scraping) | `collectors/facebook.py` |
| 4.4 | Implementar coletor Twitter/X (API v2 ou alternativa) | `collectors/twitter.py` |
| 4.5 | Modelar entidade `NewsItem` (título, URL, fonte, data, tema, conteúdo) | Modelo + migration |
| 4.6 | Endpoint para disparar coleta por tema: `POST /themes/{id}/collect` | Rota funcionando |
| 4.7 | Testes com mocks dos coletores | Cobertura unitária |

> **Pergunta ao host (antes de iniciar):** quais credenciais/APIs estão disponíveis para Google, Facebook e Twitter? Existem API keys já criadas? Há preferência por abordagem (API oficial vs scraping)?

**Critério de conclusão:** dado um tema, o sistema coleta notícias de pelo menos um canal e armazena no banco.

---

### Fase 5 — Geração de resumos

| # | Tarefa | Entregável |
|---|--------|------------|
| 5.1 | Definir interface `Summarizer` | `backend/app/services/summarizer/base.py` |
| 5.2 | Implementar sumarização via LLM (OpenAI API ou alternativa local) | `summarizer/llm.py` |
| 5.3 | Modelar entidade `Summary` (texto, tema, data, notícias vinculadas) | Modelo + migration |
| 5.4 | Endpoint `POST /themes/{id}/summarize` e `GET /themes/{id}/summaries` | Rotas funcionando |
| 5.5 | Testes | Cobertura com mock do LLM |

> **Pergunta ao host (antes de iniciar):** qual provedor de LLM usar para sumarização? OpenAI, Anthropic, modelo local (Ollama)? Há API key disponível?

**Critério de conclusão:** dado um tema com notícias coletadas, o sistema gera e armazena um resumo textual.

---

### Fase 6 — Frontend mínimo (Next.js)

| # | Tarefa | Entregável |
|---|--------|------------|
| 6.1 | Criar projeto Next.js com TypeScript, Tailwind CSS | `frontend/` com scaffold |
| 6.2 | Criar `Dockerfile` do frontend | `frontend/Dockerfile` |
| 6.3 | Atualizar `docker-compose.yml` para incluir frontend | Serviço `frontend` rodando |
| 6.4 | Página de listagem de temas | `/themes` |
| 6.5 | Página de criação de tema | `/themes/new` |
| 6.6 | Página de detalhe de tema (notícias + resumos) | `/themes/[id]` |
| 6.7 | Componente de gerenciamento de canais | UI de canais |
| 6.8 | Atualizar Makefile: lint frontend (`make lint`) | Alvo real |

**Critério de conclusão:** UI funcional acessível no browser, consumindo a API do backend, ambos rodando em Docker.

---

### Fase 7 — Testes E2E com Cypress

| # | Tarefa | Entregável |
|---|--------|------------|
| 7.1 | Configurar Cypress no projeto | `tests/cypress/` |
| 7.2 | Dockerfile para rodar Cypress | `tests/Dockerfile` ou serviço no compose |
| 7.3 | Teste E2E: criar tema, associar canal, coletar, ver resumo | Spec Cypress |
| 7.4 | Integrar no Makefile: `make test-e2e` | Alvo real |

**Critério de conclusão:** `make test-e2e` roda o fluxo completo em containers e passa.

---

### Fase 8 — Automação e polimento

| # | Tarefa | Entregável |
|---|--------|------------|
| 8.1 | Job periódico de coleta (cron ou task queue com Celery/Redis) | Coleta automática |
| 8.2 | Tilt para orquestração local (hot-reload em dev) | `Tiltfile` |
| 8.3 | Melhorar UX do frontend (loading states, error handling, notificações) | UI polida |
| 8.4 | Documentar setup no README (como rodar, variáveis de ambiente, pré-requisitos) | `readme.md` atualizado |

---

## Ordem de execução recomendada

```
Fase 0 → Fase 1 → Fase 2 → Fase 3 → Fase 6 (parcial: scaffold + listagem)
                                          ↓
                                      Fase 4 → Fase 5 → Fase 6 (completa) → Fase 7 → Fase 8
```

A sugestão é intercalar frontend e backend a partir da Fase 3, para ter feedback visual cedo.

---

## Decisões pendentes (perguntas ao host)

1. **Banco de dados:** PostgreSQL é a escolha assumida. Confirma?
2. **APIs externas:** quais credenciais existem para Google, Facebook, Twitter?
3. **LLM para resumos:** qual provedor (OpenAI, Anthropic, Ollama local)?
4. **Autenticação:** o MVP precisa de login/auth ou é uso pessoal/local?
5. **Colima:** já está instalado e configurado no host? Ou prefere Docker Desktop?
6. **Escopo do MVP:** a Fase 4 (coletores) é a mais complexa por depender de APIs externas. Deseja começar com apenas um canal (ex: Google) e expandir depois?

---

## Próxima ação sugerida

Iniciar pela **Fase 0** (estrutura + Git) seguida da **Fase 1** (backend mínimo com health check rodando em Docker). Isso estabelece o ciclo implementar → rodar → testar desde o primeiro passo.

Comando sugerido para iniciar:

```bash
make agent-task TASK="Executar Fase 0 do plano em docs/plans/20260311-startup/plan.md"
```
