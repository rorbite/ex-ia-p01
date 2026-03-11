# Fase 6 — Frontend mínimo (Next.js)

**Data:** 2026-03-11

## Descrição

Implementação do frontend mínimo do projeto p01, utilizando Next.js 16 com TypeScript e Tailwind CSS v4. O frontend consome a API REST do backend via proxy (middleware) e oferece uma interface completa para gerenciamento de temas, visualização de notícias coletadas, resumos gerados e gerenciamento de canais.

## Tarefas realizadas

| # | Tarefa | Status |
|---|--------|--------|
| 6.0 | Adicionar CORS middleware ao backend (FastAPI) | OK |
| 6.1 | Criar projeto Next.js com TypeScript + Tailwind CSS | OK |
| 6.2 | Criar Dockerfile do frontend (multi-stage, standalone) | OK |
| 6.3 | Atualizar docker-compose.yml com serviço frontend | OK |
| 6.4 | Página de listagem de temas (`/themes`) | OK |
| 6.5 | Página de criação de tema (`/themes/new`) | OK |
| 6.6 | Página de detalhe de tema com notícias + resumos (`/themes/[id]`) | OK |
| 6.7 | Componente de gerenciamento de canais (`/channels`) | OK |
| 6.8 | Atualizar Makefile: `make lint` roda ESLint no frontend + ruff no backend | OK |

## Arquitetura

- **Framework:** Next.js 16 (App Router, standalone output)
- **Estilo:** Tailwind CSS v4
- **Proxy API:** Middleware em `src/middleware.ts` que reescreve `/api/*` para `BACKEND_URL` em runtime
- **Layout:** Sidebar com navegação (Themes, Channels) + área de conteúdo principal
- **Comunicação:** Client components com `fetch` via `/api/...` (proxy transparente)

## Arquivos criados

- `frontend/src/app/layout.tsx` — layout raiz com sidebar
- `frontend/src/app/page.tsx` — redirect para /themes
- `frontend/src/app/globals.css` — estilos globais Tailwind
- `frontend/src/app/themes/page.tsx` — listagem de temas
- `frontend/src/app/themes/new/page.tsx` — formulário de criação
- `frontend/src/app/themes/[id]/page.tsx` — detalhe com tabs (News, Summaries, Channels)
- `frontend/src/app/channels/page.tsx` — gerenciamento de canais
- `frontend/src/lib/api.ts` — cliente API (fetch wrapper)
- `frontend/src/lib/types.ts` — tipos TypeScript (Theme, Channel, NewsItem, Summary)
- `frontend/src/middleware.ts` — proxy de `/api/*` para o backend
- `frontend/Dockerfile` — build multi-stage (deps → builder → runner)
- `frontend/.dockerignore` — exclui node_modules e .next do contexto Docker

## Arquivos modificados

- `backend/app/main.py` — adicionado CORSMiddleware
- `docker/docker-compose.yml` — adicionado serviço `frontend` na porta 3000
- `Makefile` — `make lint` agora roda ruff (backend) + eslint (frontend)
- `frontend/next.config.ts` — configurado `output: "standalone"`
- `frontend/package.json` — gerado por create-next-app (Next.js 16, React 19, Tailwind v4)

## Verificação

- `make docker-up` sobe backend + frontend + db
- `curl localhost:8000/health` → 200 `{"status":"ok"}`
- `curl localhost:3000/api/health` → 200 (proxy funcional)
- `curl localhost:3000/themes` → 200 (página HTML)
- `make test` → 58 testes passando
- `npx eslint .` no frontend → sem erros
