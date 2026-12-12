# Environment baseline — autonomous-genesis-network

Fonte unica de ambiente deste repo. O `.env.example` anotado aponta para ca.

## Codigo proprio

**Zero variaveis de ambiente usadas** — em `main` (sem codigo proprio) e no
prototipo Python da branch (deterministico, stdlib-only; a unica mencao a
nome de chave ali e um teste que assert que `API_KEY` **nao** aparece no
repr/saida). O `.env.example` e o template generico do installer AIOX 5.4.1.

## Classificacao das 18 chaves do template (censo 2026-12-12)

| Grupo | Chaves |
|---|---|
| Referenciadas so pelo vendor/templates (tooling AIOX local) | `DEEPSEEK_API_KEY`, `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY` (tambem em docs de skills), `OPENAI_API_KEY`, `EXA_API_KEY`, `GITHUB_TOKEN`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `CLICKUP_API_KEY`, `N8N_API_KEY`, `RAILWAY_TOKEN`, `VERCEL_TOKEN`, `NODE_ENV` |
| Zero referencias em arquivos rastreados | `CONTEXT7_API_KEY`, `N8N_WEBHOOK_URL`, `SENTRY_DSN`, `AIOX_VERSION` |

Mantido anotado (nao podado nesta onda): podar chaves que templates vendor
referenciam exige confirmar consumo real do tooling; as 4 sem uso algum sao
candidatas seguras a remocao em decisao propria. O `.env` local espelha as
18 chaves do template e so tem os defaults nao-secretos preenchidos.

## Runtime real por arvore

| Arvore | Runtime |
|---|---|
| `main` | Node 24 de tooling (`.nvmrc`) p/ o gate estrutural; vendor JS nao executado pelo gate |
| `mvp/local-prototype` | Python >=3.14 (`pyproject.toml` da branch); unittest stdlib; zero env vars |

## Arquivos locais

- `.env` — local, **gitignored** (o verify falha se rastreado).
- `.env.example` — template de vendor anotado; sem valores reais.
