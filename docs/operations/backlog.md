# Backlog operacional - autonomous-genesis-network

Documento vivo de pendencias (padrao P1 do `aio-setup-playbook/aiox/repo-structure-standard.md`).
Criado pelo ciclo diario `repo-maintainer` em 2026-12-12 (correcao documental segura, sem mudanca de produto).

## Daily inspection 2026-12-12 (repo-maintainer)

- Inspected: branch `main` sync 0/0, working tree clean, sem stash/conflitos, `.env` nao rastreado, ultimo commit `77c92ad`. Historico curto: 3 commits em 7 dias (`Initial commit` + instalacao AIOX + ativacao de skills). (Snapshot da inspecao diaria; HEAD avancou p/ `f7a2814` no mesmo dia e a secao BAIXA sobre a branch de produto estava subdimensionada — ver corrigendum/revisao abaixo.)
- **MEDIA - estrutura P0/P1 ausente**: sem `docs/` (alem deste arquivo), `CHANGELOG.md`, `CONTRIBUTING.md`, `LICENSE`, `.editorconfig`, `.nvmrc`, `.env.example` alinhado a projeto real, `scripts/verify.*` e workflow de CI. Repo contem essencialmente runtime AIOX instalado + `README.md`. Estruturacao em onda propria, com aprovacao do CEO.
- **MEDIA - README stub**: `README.md` contem apenas o titulo (sem papel/objetivo/quickstart). Expandir na onda de estruturacao a partir do mandato/decisoes do CEO, sem inventar escopo.
- **BAIXA**: branch remota `mvp/local-prototype` existente; destino (merge/descartar) exige decisao do CEO, nao executada automaticamente.

## Pendente

- [x] **MEDIA** Onda de estruturacao P0/P1 adaptada (CEO autorizou 2026-12-12): docs index/operations/architecture, CHANGELOG, LICENSE, SECURITY/CONTRIBUTING/CODEOWNERS (ausentes), .editorconfig/.nvmrc/.gitattributes, `scripts/verify.mjs` estrutural. Ver revisao abaixo.
- [x] **CRITICA (reclassificada de BAIXA)** — RESOLVIDA em 2026-12-23: T07 corrigido na branch (commit `8af0f64`), suíte verde anexada (`Ran 15 tests — OK (skipped=1)`), merge ordinario executado para `main` na promocao Fase 1. Evidencia anexada no commit da promocao e em `docs/operations/verification.md`. Tag de preservacao `preservation/mvp-local-prototype-2026-12-12` (`47118ec`) mantida.

## Corrigendum 2026-12-12 (revisao multi-lente — nao reescreve a inspecao acima)

- Item BAIXA original ("branch remota existente; destino exige decisao") subdimensiona o fato: `mvp/local-prototype` e a **unica copia do produto** (29 commits I1–I5, `src/agn/`, testes). Severidade corrigida p/ **CRITICA** enquanto for a unica copia fora da default.
- Historico de `main` no snapshot dizia 3 commits; com o proprio backlog sao 4.
- A suite documentada como verde nos docs I5 da branch **nao reproduz**: execucao real nesta onda = 15 testes, 13 pass, **1 ERROR (T07)**, 1 skip (T15). Evidencia em `verification.md`.

## Revisao multi-lente 2026-12-12 (raio-x)

- Inventario/auditoria/revisao em `docs/reports/REVIEW-2026-12-12-INVENTORY-AUDIT.md`; plano (Opcoes A/B/C, fases 0-4) em `docs/architecture/ARCHITECTURE.md`.
- **Discovery principal:** inverso dos placeholders irmaos — o produto existe e e disciplinado (simulador sintetico fail-closed, stdlib-only), mas esta invisivel na default e com **gate vermelho proprio** (T07: contrato `ReadbackResult.exists` inexistente entre teste e `persistence.py`).
- Corrigido (fallback minimo + estrutura): tag `preservation/mvp-local-prototype-2026-12-12` (`47118ec…`) pushada; README honesto ("main nao contem produto executavel" + ponteiro p/ branch + resultado real da suite); SECURITY/CONTRIBUTING/CODEOWNERS criados; `.gitignore` de credenciais/Python, `.env.example` anotado como vendor (prototipo usa zero vars), gate estrutural `npm run verify` + `ci.yml`, Node 24 (tooling), `dependabot.yml` agrupado, `.gitattributes`/`.editorconfig`, `core-config.yaml` Windows, refs conferidas (2 heads remotas, sem stale).
- **Nao executado deliberadamente:** merge da branch (gate exige suite verde; corrigir T07 e mudanca de produto — semantica de `exists`/excecao p/ run ausente — em ciclo proprio na branch); nenhuma branch deletada; vendor intocado exceto L3 + audit fix lockfile-only.
- **Dependabot (externa):** alertas nos manifests vendorizados (prod-only `.aiox-core` 1H+2M; health-dashboard 1 critical so em dev); audit fix nao-breaking em commit proprio. Sem `dependabot.yml` pre-existente nem PRs (nenhum PR jamais aberto).
- **Decisoes CEO/produto:** intencao real alem do simulador (gate Fase 4: rede/agentes reais = programa novo; senao manter harness fail-closed com disclaimer nome×escopo); plano p/ protection/secret-scanning; assinatura de commits; LICENSE definitiva.
- **Nunca na rotina:** tratar a branch como descartavel; usar `RUN-I5.bat` como gate (faz pull no runner); afirmar suite verde sem execucao anexada; editar vendor L1/L2.

## Baseline

- 2026-12-12: inspecao somente-leitura + este backlog. Nenhum teste/verify disponivel; nenhuma logica de produto alterada.

## Registro 2026-12-13 (onda estate - manutencao)

- [x] **Secret scanning + push protection + Dependabot security updates habilitados** no GitHub (security_and_analysis = enabled nos tres) e Dependabot alerts ativados - ver padrao em aio-setup-playbook/aiox/repo-structure-standard.md (secao seguranca de repositorio).
- [x] **PRs draft obsoletos de 2026-11-27 fechados como superseded** quando aplicavel (conteudo ja incorporado em main); nenhum merge forcado.
- [x] **Correcoes seguras desta onda** aplicadas e verificadas localmente (verify ALL OK onde existe).
