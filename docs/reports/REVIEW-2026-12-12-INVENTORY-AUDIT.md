# REVIEW-2026-12-12 — Inventario, auditoria multi-lente e revisao (autonomous-genesis-network)

> Relatorio formal da rodada de 2026-12-12 (CEO: todos os repos passam pelo
> processo completo; pendencias autorizadas). Evidencia ponto-no-tempo:
> nao reescrever. Plano vivo: `../architecture/ARCHITECTURE.md`.
> Pendencias vivas: `../operations/backlog.md`.

## 1. Inventario

| Item | Evidencia |
|---|---|
| Versionados (`main`) | 1.516 arquivos; proprios ≈ 4 (README stub 28B, backlog, `.env.example`/`.gitignore` de template); `.aiox-core` 1.191 + espelhos 321 |
| Produto | **Fora da default:** branch `mvp/local-prototype` @ `47118ec` (29 commits, 18 arquivos: `src/agn/*.py`, `tests/test_i5_integrated.py`, docs I1–I5, `pyproject.toml` Python >=3.14 zero deps). Simulador sintetico fail-closed, single-process, sem rede/agentes/execucao real |
| Testes | `main`: nenhum. Branch: unittest 15 casos (T01–T15) — **vermelho medido** (ver §5) |
| Git | `main` @ `f7a2814` 0/0; default = `main` (3 vias); divergencia `3 × 29` desde `f431df3`; **nenhum PR na historia**; refs nao stale (2 heads) |
| CI | Zero workflows/runs pre-rodada em qualquer arvore |
| Segredos | `.env` ignorado/nunca versionado (so defaults do template); `.env.example` 18 chaves vendor, zero uso nas duas arvores |
| Deps/vulns | Vendor: `.aiox-core` 3 (prod); health-dashboard 14 (1 critical so dev; prod-only 3). Nenhum manifesto de produto em `main`; branch zero-deps |

## 2. Auditoria (3 lentes independentes, read-only)

1. **Codigo/arquitetura/produto** — CRITICA ×3: produto so na branch
   nao-merged; backlog enterra a branch como BAIXA (risco de descarte da
   unica copia); zero verificacao reproduzivel (docs I5 declaram suite
   "pending" e o claim 14-pass nao reproduz). ALTA: nome × escopo (sem
   rede/agentes/CLI; `main` nem o simulador e); `RUN-I5.bat` incompativel
   com gate (pull no runner); `start_run` legado contorna o policy engine.
2. **Git/CI/deps** — CRITICA: produto fora da `main` + critical dev do
   health-dashboard (prod-only 0). ALTA: `.gitignore` fragil (provado);
   runtime `.aiox-core` prod 1H+2M; sem protection/scanning/assinatura.
3. **Estrutura/docs** — Encoding limpo em bytes (0 invalidos/1.516);
   ALTA: backlog subdimensiona divergencia `3×29` e diz "sem teste"
   ignorando a branch; P0/P1 ausente incl. SECURITY/CONTRIBUTING/CODEOWNERS
   inexistentes; MEDIA: `.env.example` generico sem baseline; EOL sem politica.

## 3. Sugestoes de arquitetura da equipe (resumo)

Opcoes em `../architecture/ARCHITECTURE.md`: **A (adotada como plano)**
consolidar na `main` via merge ordinario **gateado por suite verde** +
Fase 2 de verificabilidade (verify unittest, pyproject instalavel, CI
Python); **B** formalizar status quo (rejeitada: perpetua invisibilidade);
**C** extrair p/ repo Python proprio (rejeitada agora: desproporcional sem
escopo decidido). Fases 0–4; Fase 4 = gate de intencao do CEO alem do
simulador.

## 4. Revisao — correcoes aplicadas nesta rodada (autorizadas pelo CEO)

| Sev. | Achado | Correcao |
|---|---|---|
| CRITICA | Produto invisivel na default; backlog BAIXA perigoso | Fase 0 aplicada: tag `preservation/mvp-local-prototype-2026-12-12` (`47118ec603a0bdb069e49b2ef95bfb9402f79e6c`) pushada; backlog corrigido (corrigendum datado, severidade → CRITICA, snapshot anotado); README honesto com ponteiro p/ branch |
| CRITICA | Zero verificacao reproduzivel (claim 14-pass falso) | Suite executada de fato em worktree temporario: **13 pass, T07 ERROR, T15 skip** — evidencia registrada em `verification.md`/README; gate de promocao formalizado. Nenhum "verde" afirmado sem execucao |
| ALTA | `main` sem gate algum; docs de governanca ausentes | `scripts/verify.mjs` estrutural (+ honesty guards) e `ci.yml`; SECURITY/CONTRIBUTING/CODEOWNERS criados; README deixa de ser stub |
| ALTA | `.gitignore` fragil | `.env.*` (+`!.env.example`), credenciais, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.venv/`, `coverage/` |
| MEDIA | `.env.example` generico | Anotado como vendor; classificacao das 18 chaves (4 zero-usouniversal) em `env-baseline.md`; prototipo usa zero vars |
| MEDIA | P0/P1 ausente | docs index + operations + architecture, CHANGELOG, LICENSE, `.editorconfig`/`.nvmrc`/`.gitattributes` (`.bat` CRLF p/ a linhagem do runner) |
| Config | Flags legadas | `core-config.yaml`: docker/coderabbit `false` p/ este Windows |

**Nao executado, deliberadamente:** o merge da branch. O gate da Fase 1
exige suite verde; T07 e mismatch de contrato teste×API
(`ReadbackResult` sem campo `exists` esperado pelo teste p/ run ausente) —
corrigir exige decidir semantica de produto na branch, em ciclo proprio.
Promover codigo vermelho p/ a default trocaria o defeito de lugar.
Merge-tree medido limpo (exit 0) e revert path documentados p/ a Fase 1.
Separado: `npm audit fix` nao-breaking no health-dashboard (commit proprio).

## 5. Evidencia

- Branch suite (pre/gate, worktree temporario descartavel, Python 3.14.7):
  `py -3.14 -m unittest discover -s tests -v` → **Ran 15, FAILED
  (errors=1, skipped=1)**; T01–T06/T08–T14 ok; T07 ERROR
  `AttributeError: 'ReadbackResult' object has no attribute 'exists'`;
  T15 skipped por design (export nao implementado).
- `git merge-tree --write-tree origin/main origin/mvp/local-prototype` →
  exit 0, sem conflitos (dry-run apenas; nenhum merge executado).
- `node scripts/verify.mjs` → **ALL OK** (gate estrutural de `main`).
- YAML de `ci.yml` + `dependabot.yml` parseado OK; `git check-ignore` OK.
- Tag de preservacao pushada; **nenhuma branch deletada/mergeada**.
- CI remota custom: **nao observada** (workflow criado nesta onda).
- Rotina diaria formalizada no playbook (commit proprio) + registro Notion.

## 6. Pendencias (backlog vivo)

- **CRITICA/produto:** ciclo proprio na branch p/ corrigir contrato T07 →
  suite verde anexada → Fase 1 (merge ordinario gateado) → Fase 2
  (verify/CI Python) → Fase 3 (aposentar branch pos-CI-verde).
- **GPU/Fase 4 (CEO):** intencao real alem do simulador sintetico
  (rede/agentes reais = programa novo; senao disclaimer + arquivar ambicoes).
  Lacunas declaradas da branch: T15, I6 nao iniciado, AUD9-01/02 abertos,
  revisor independente nao atribuido.
- **Externo:** protection/secret-scanning (plano), assinatura de commits,
  triagem Dependabot vendor, LICENSE definitiva.
