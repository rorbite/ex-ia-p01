# Guia de API keys — Fase 4 (Coleta de notícias)

**Referência:** [Plano de startup](../../plans/20260311-startup/plan.md) — Fase 4 (Google, Facebook, Twitter).

Este documento descreve como obter as credenciais necessárias para os coletores de notícias e onde registrá-las no projeto.

---

## Resumo rápido

| Canal    | Abordagem recomendada        | Credenciais necessárias                    | Custo / limite                    |
|----------|-----------------------------|--------------------------------------------|-----------------------------------|
| Google   | RSS (sem key) ou Custom Search API | Opcional: API Key + Search Engine ID (cx) | RSS: grátis; API: 10k consultas/dia grátis |
| Facebook | Graph API                   | App ID, App Secret, Access Token           | Grátis com limites por app       |
| Twitter/X| API v2                      | API Key, API Secret, Bearer Token (ou OAuth 2) | Plano Free: 500 posts + 100 reads/mês |

---

## 1. Google

### Opção A — Google News RSS (sem API key)

- **Vantagem:** grátis, sem cadastro, sem limite rígido.
- **Uso:** consumir feeds como `https://news.google.com/rss/search?q=...&hl=pt-BR`.
- **Credenciais:** nenhuma. Pode implementar o coletor Google usando só RSS.

### Opção B — Custom Search JSON API (para busca web/notícias mais controlada)

1. **Criar um Programmable Search Engine (CSE)**
   - Acesse: [Programmable Search Engine – Create](https://programmablesearchengine.google.com/controlpanel/create).
   - Faça login com conta Google.
   - Defina nome, idioma e (opcional) sites a buscar. Lista sugerida de sites de notícias: [google-search-sites.md](google-search-sites.md).
   - Após criar, anote o **Search Engine ID** (`cx`) — aparece no painel do CSE.

2. **Criar API Key**
   - Acesse: [Google Cloud Console](https://console.cloud.google.com/).
   - Crie ou selecione um projeto.
   - Menu **APIs & services** → **Credentials** → **Create credentials** → **API key**.
   - (Recomendado) Restrinja a chave: **API restrictions** → só **Custom Search API**; opcionalmente **Application restrictions** (IP ou referrer).

3. **Ativar a API**
   - **APIs & services** → **Library** → procure **Custom Search API** → **Enable**.

**Credenciais para o coletor Google (Custom Search):**

- `GOOGLE_API_KEY` — a API key criada acima.
- `GOOGLE_CSE_ID` ou `GOOGLE_CX` — o Search Engine ID (cx) do CSE.

**Limite:** 100 consultas/dia grátis (por projeto); até 10k/dia em cotas maiores. Excedente pago.

---

## 2. Facebook (Meta) — Graph API

1. **Conta de desenvolvedor**
   - Acesse: [Meta for Developers](https://developers.facebook.com/).
   - Faça login e aceite os termos de desenvolvedor se for a primeira vez.

2. **Criar um app**
   - **My Apps** → **Create App** → escolha tipo (ex.: **Other** ou **Business** para uso server-side).
   - Preencha nome do app e email de contato.
   - No painel do app você verá:
     - **App ID**
     - **App Secret** (clique em **Show** e guarde em local seguro).

3. **Access Token**
   - **User Token (curta duração):** [Graph API Explorer](https://developers.facebook.com/tools/explorer) → selecione seu app → **Generate Access Token** → autorize as permissões necessárias (ex.: `pages_read_engagement`, `pages_show_list` para páginas).
   - **App Token (longa duração, server-to-server):**  
     `GET https://graph.facebook.com/oauth/access_token?client_id={APP_ID}&client_secret={APP_SECRET}&grant_type=client_credentials`  
     Retorna um token que não expira (mas vinculado ao app).

Para **ler conteúdo público de páginas/posts** (ex.: notícias de páginas de mídia), normalmente usa-se **App Token** ou **User Token** com permissões de Page.

**Credenciais para o coletor Facebook:**

- `FACEBOOK_APP_ID` — App ID do app.
- `FACEBOOK_APP_SECRET` — App Secret.
- `FACEBOOK_ACCESS_TOKEN` — Access Token (App Token ou User Token, conforme uso).

**Documentação:** [Graph API – Get Started](https://developers.facebook.com/docs/graph-api/get-started/).

---

## 3. Twitter / X — API v2

1. **Conta de desenvolvedor**
   - Acesse: [X Developer Portal](https://developer.x.com/).
   - Faça login com a conta X (Twitter).
   - Se for novo: [Apply for access](https://developer.x.com/en/portal/petition/essential/basic-info) — escolha o nível (ex.: **Free** para começar).

2. **Criar um projeto e um app**
   - No portal: **Projects & Apps** → crie um **Project** e dentro dele um **App**.
   - No app você terá acesso a:
     - **API Key** (Consumer Key)
     - **API Secret** (Consumer Secret)
     - **Bearer Token** (para autenticação v2, apenas leitura em muitos casos)
   - **Importante:** o **API Secret** e o **Bearer Token** são mostrados apenas uma vez; guarde em local seguro.

3. **OAuth 2.0 (opcional, para ações em nome do usuário)**
   - No mesmo app: **Keys and tokens** → **Client ID** e **Client Secret** para OAuth 2.0.
   - Para apenas ler timeline pública ou buscar tweets por termo, o **Bearer Token** costuma ser suficiente (no plano Free há limite de reads/mês).

**Credenciais para o coletor Twitter/X:**

- `TWITTER_API_KEY` — API Key (Consumer Key).
- `TWITTER_API_SECRET` — API Secret (Consumer Secret).
- `TWITTER_BEARER_TOKEN` — Bearer Token (recomendado para leitura na API v2).

**Limites (exemplo plano Free):** 500 posts e 100 reads por mês. Planos pagos aumentam limites.

**Documentação:** [Getting access to the Twitter API](https://developer.x.com/en/docs/twitter-api/getting-started/getting-access-to-the-twitter-api).

---

## Onde guardar as credenciais no projeto

- **Nunca** commitar API keys no repositório.
- Usar variáveis de ambiente (ex.: no `docker-compose.yml` ou em um `.env` fora do Git).
- Criar um `.env.example` (sem valores reais) listando as chaves esperadas, para outros devs e para você.

### Exemplo `.env.example` (coletores Fase 4)

```bash
# ----- Fase 4: Coletores de notícias -----

# Google (Custom Search API; deixe em branco para usar só RSS)
GOOGLE_API_KEY=
GOOGLE_CSE_ID=

# Facebook (Graph API)
FACEBOOK_APP_ID=
FACEBOOK_APP_SECRET=
FACEBOOK_ACCESS_TOKEN=

# Twitter/X (API v2)
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_BEARER_TOKEN=
```

O backend deve ler essas variáveis (ex.: `os.getenv("GOOGLE_API_KEY")` ou um módulo `app.core.config`) e repassar aos coletores.

---

## Resposta à pergunta do plano (Fase 4)

> *Quais credenciais/APIs estão disponíveis para Google, Facebook e Twitter? Existem API keys já criadas? Há preferência por abordagem (API oficial vs scraping)?*

- **Google:** pode começar sem keys usando apenas **Google News RSS**. Se quiser mais controle, crie **API Key + CSE** (Custom Search) conforme a Opção B acima.
- **Facebook:** é necessário **criar um app** em Meta for Developers para obter App ID, App Secret e Access Token (recomendado API oficial; scraping viola os termos de uso).
- **Twitter/X:** é necessário **acesso ao Developer Portal** e criar um app para obter API Key, Secret e Bearer Token; plano Free tem limites baixos (100 reads/mês), considere começar com um canal só (ex.: Google) e adicionar Twitter quando houver plano adequado.

Se você já tiver alguma dessas chaves (por exemplo, Google ou Facebook), basta preencher o `.env` com os valores e deixar em branco as que não for usar; o código dos coletores pode verificar a presença da variável antes de usar cada canal.
