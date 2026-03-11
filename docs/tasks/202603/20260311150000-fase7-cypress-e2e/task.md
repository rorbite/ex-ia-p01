# Fase 7 — Testes E2E com Cypress

**Data:** 2026-03-11

## Descrição

Configuração de testes end-to-end com Cypress rodando em containers Docker. O fluxo completo testado inclui: criação de tema, seed de canais, associação de canal a tema, coleta de notícias (mockada), geração de resumo (mockado) e exclusão de tema.

## Tarefas realizadas

- **7.1** — Configuração do projeto Cypress em `tests/` (package.json, cypress.config.ts, tsconfig.json, support files)
- **7.2** — Dockerfile para rodar Cypress + serviço `cypress` no docker-compose (com profile `e2e`)
- **7.3** — Spec E2E (`full-flow.cy.ts`) cobrindo o fluxo completo: criar tema → seed canais → associar canal → coletar notícias → gerar resumo → verificar → excluir tema
- **7.4** — Alvo `make test-e2e` no Makefile

## Decisões técnicas

- **Cypress em Docker:** utiliza a imagem `cypress/base:24.14.0` como base, com `wait-on` para aguardar o frontend estar pronto antes de iniciar os testes.
- **Healthchecks no docker-compose:** adicionados healthchecks ao PostgreSQL (via `pg_isready`) e ao backend (via `GET /health`) para garantir ordem correta de startup e evitar race conditions.
- **Mocks de APIs externas:** as chamadas de coleta (external APIs) e sumarização (LLM) são mockadas via `cy.intercept()` no Cypress, garantindo que os testes sejam determinísticos e não dependam de credenciais externas.
- **Profile `e2e`:** o serviço Cypress só sobe quando o profile `e2e` é ativado, não interferindo no `docker-compose up` normal.

## Critério de conclusão

`make test-e2e` roda o fluxo completo em containers e passa (2 specs, 2 passing).

## Arquivos criados

- `tests/package.json`
- `tests/package-lock.json`
- `tests/tsconfig.json`
- `tests/cypress.config.ts`
- `tests/Dockerfile`
- `tests/cypress/support/e2e.ts`
- `tests/cypress/support/commands.ts`
- `tests/cypress/e2e/full-flow.cy.ts`

## Arquivos modificados

- `docker/docker-compose.yml` — adicionado serviço `cypress` com profile `e2e`, healthchecks em `db` e `backend`, e `depends_on` com `condition`
- `Makefile` — adicionado alvo `test-e2e`
