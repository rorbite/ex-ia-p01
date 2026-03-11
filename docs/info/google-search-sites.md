# Sites para pesquisa Google (Custom Search / scraper)

**Uso:** ao configurar um **Programmable Search Engine** (CSE) com “Search specific sites or pages”, use esta lista como referência de domínios para o coletor de notícias (Fase 4). Também pode servir para restringir ou priorizar fontes em scrapers ou filtros.

**Referência:** [Guia de API keys (Google)](api-keys-fase4.md#1-google).

---

## Regras do CSE (relembre)

- **Site inteiro:** `www.exemplo.com/*`
- **Parte do site:** `www.exemplo.com/secao/*`
- **Domínio inteiro:** `*.exemplo.com`
- Máximo **50 domínios distintos** por CSE.
- Não é permitido: `*.com`, `*.com.br`, `*.blogspot.com`, etc.

---

## Lista sugerida de sites de notícias

Cole um domínio por linha no painel do CSE (ou use um subconjunto). Ordem alfabética por domínio.

### Internacionais

```
www.bbc.com/*
www.bbc.co.uk/*
www.cnn.com/*
www.elpais.com/*
www.lemonde.fr/*
www.nytimes.com/*
www.reuters.com/*
www.theguardian.com/*
www.washingtonpost.com/*
```

### Brasil

```
www.cnnbrasil.com.br/*
www.estadao.com.br/*
www.g1.globo.com/*
www.infomoney.com.br/*
www.terra.com.br/*
www.uol.com.br/*
www.valor.com.br/*
```

### Exemplos por seção (opcional)

Para restringir a uma editoria específica:

```
www.estadao.com.br/politica/*
www.estadao.com.br/economia/*
www.g1.globo.com/economia/*
www.g1.globo.com/tecnologia/*
```

---

## Como usar

1. **CSE “Search specific sites”:** no [painel do CSE](https://programmablesearchengine.google.com/controlpanel/create), em “Sites to search”, adicione as linhas desejadas (ex.: 5–15 domínios para começar).
2. **Scraper/coletor:** esta lista pode ser usada como configuração (ex.: lista de domínios permitidos ou prioritários) no coletor Google do backend.
3. **Manutenção:** edite o CSE ou a config do app ao adicionar ou remover fontes.

Se preferir buscar na **web inteira** em vez de sites específicos, escolha “Search the entire web” ao criar o CSE e não preencha a lista de sites.

---

## Resultado da criação do CSE

Após criar o mecanismo de pesquisa, o Google exibe algo como:

**Seu novo mecanismo de pesquisa foi criado.**  
Copie o código a seguir e cole na seção `<body>` do site, onde você quer que a caixa de pesquisa e os resultados sejam renderizados:

```html
<script async src="https://cse.google.com/cse.js?cx=b675d2c563e3347de"></script>
<div class="gcse-search"></div>
```

- **Para o backend (Custom Search API):** o valor do parâmetro **`cx`** é o **Search Engine ID**. Use-o no `.env` como `GOOGLE_CSE_ID=b675d2c563e3347de` (junto com `GOOGLE_API_KEY` da Google Cloud Console).
- **Para o frontend:** o trecho acima pode ser usado em qualquer página onde quiser exibir a caixa de pesquisa e os resultados do CSE.
