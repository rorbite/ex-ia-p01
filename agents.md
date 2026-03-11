# Instruções para o agente (p01)

- **Raiz do projeto:** este diretório (p01). Todas as construções devem ser feitas a partir daqui como raiz.
- **Operações padrão:** usar os scripts em `tooling/` e o Makefile para build, teste e Docker. Preferir `make build`, `make test`, `make docker-up`, `make docker-down`, `make lint` quando existirem.
- **Ciclo de trabalho:** implementar → executar → testar → corrigir em loop até estabilizar. Rodar testes após mudanças (ex.: `make test`).
- **Docker local:** usar Docker (com Colima/Kind/Tilt conforme o projeto) para executar e testar as construções.
- **Quando invocado via CLI:** usar `agent --workspace <path-to-p01> ...` com `-f` para auto-aprovar comandos no terminal. O host pode invocar `make agent-run` ou `make agent-task TASK="..."` a partir de p01.

- **Documentar a evolução:** ao concluir uma tarefa, registrar em `docs/tasks/` com a seguinte estrutura:
  - **Caminho:** `docs/tasks/{YYYYMM}/{YYYYMMDDhhmmss}-{sumário-da-task}/`
  - Exemplo: `docs/tasks/202603/20260311143022-add-endpoint-health/`
  - Dentro do diretório, criar um markdown (ex.: `task.md` ou `README.md`) com:
    - descrição da tarefa realizada;
    - referências aos arquivos **criados**, **modificados** e **excluídos** (caminhos relativos à raiz p01).
  - O sumário no nome do diretório deve ser curto, em minúsculas, com hífens (slug), refletindo o que foi feito.

Consulte também [readme.md](readme.md) para objetivos do projeto e processo de desenvolvimento.
