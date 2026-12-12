# Architecture — autonomous-genesis-network

Documento vivo de arquitetura. Decisoes datadas ficam em `docs/reports/`;
este arquivo descreve o estado atual, as opcoes avaliadas e o plano adotado.

## O que o repo e (realidade verificada)

Duas arvores divergentes desde o commit inicial `f431df3`:

| Arvore | Conteudo | Estado |
|---|---|---|
| `main` (`f7a2814`) | Runtime AIOX vendorizado (1.191 + 321 espelhos) + backlog. **Sem produto executavel, sem testes, sem CI ate esta onda.** | Default branch; clone padrao nao revela o produto |
| `origin/mvp/local-prototype` (`47118ec`, 29 commits) | Prototipo Python `src/agn/` (dominio tipado, workflow local em memoria, `FailClosedPolicyEngine` FC-001..FC-014, persistencia SQLite com snapshot SHA-256/readback), `tests/test_i5_integrated.py` (T01–T15), docs I1–I5, `pyproject.toml` (Python >=3.14, zero deps) | Unica copia do produto; **nunca** mergeada nemvia PR (nenhum PR na historia) |

Natureza honesta do prototipo: **simulador sintetico single-process** —
sem rede, agentes autonomos, CLI/API/UI ou execucao real de tarefas;
saidas sao fixtures simuladas com IDs `SYN-*`, tarefas nunca despachadas,
efeito externo sempre DENY. O codigo e mais honesto que o nome do repo;
o defeito e de publicacao (produto invisivel na default) e de verificacao
(suite vermelha T07, sem CI/log), nao de disciplina interna.

## Opcoes avaliadas (raio-x 2026-12-12)

| Opcao | Resumo | Veredito |
|---|---|---|
| **A — Consolidar na `main` deste repo (merge gateado + Fase 2)** | Promover a branch via merge ordinario apos suite verde; tornar verificavel com verify/CI Python. | **Adotada como plano.** Historico preservado, conjuntos disjuntos (merge-tree limpo medido), reversivel (`revert -m 1`). Bloqueada hoje pelo gate vermelho T07. |
| B — Formalizar o status quo (`main` placeholder, branch = produto) | Aceitar clone padrao sem produto e branch de vida longa. | Rejeitada: perpetua invisibilidade do produto e o risco de descarte por leitura errada do backlog (foi o que a classificacao BAIXA fez). |
| C — Extrair p/ repo Python proprio e aposentar este | Repoodio limpo sem vendor JS. | Rejeitada por desproporcionalidade agora: prototipo 0.1.0 sem escopo real decidido (Fase 4); custo de transferencia/URLs sem beneficio. Revisitar no gate de intencao. |

## Plano adotado (fases gateadas, reversiveis)

- **Fase 0 — Congelar (aplicada 2026-12-12):** tag
  `preservation/mvp-local-prototype-2026-12-12` =
  `47118ec603a0bdb069e49b2ef95bfb9402f79e6c` pushada; branch intocada;
  fallback minimo documentado (README/backlog honestos).
- **Fase 1 — Corrigir e promover (BLOQUEADA pelo gate vermelho):** em
  ciclo de produto proprio, decidir a semantica do contrato T07 na branch
  (campo `exists` em `ReadbackResult` OU excecao/retorno p/ run ausente) e
  obter `Ran 15 tests ... OK (skipped=1)` anexado. So entao merge ordinario
  (nao squash/rebase) p/ `main`; gates: merge-tree limpo reverificado,
  diff pos-merge vazio em `.aiox-core`/espelhos. Rollback: `revert -m 1`.
- **Fase 2 — Tornar verificavel em `main`:** `scripts/verify.ps1` +
  `verify.sh` rodando unittest sem `git pull`/`pause`/lock de branch
  (`RUN-I5.bat` vira atalho); `pyproject.toml` com `[build-system]` e
  pacote `src/` instalavel (`pip install -e .` + import fora do repo);
  CI `python-tests.yml` (windows+ubuntu × 3.14) cujo primeiro run verde
  e o marco de evidencia reproduzivel. Sem diff de comportamento em
  `src/`/`tests/` alem do merge/decisao T07.
- **Fase 3 — Aposentar a branch (so pos-merge publicado + CI verde):**
  deletar `origin/mvp/local-prototype` (tag da Fase 0 preserva; restauracao
  por push da tag p/ o nome da branch).
- **Fase 4 — Gate de intencao (CEO, nao executar sem mandato):** se
  "rede autonoma" real for escopo → programa novo (stories I6+, desenho
  proprio; candidato a remover vendor em commit dedicado ou Opcao C). Se
  nao for → manter harnessfail-closed com disclaimer nome × escopo e
  arquivar ambicoes nao financiadas.

## Invariantes a preservar

- Branch portadora de produto nunca e tratada como descartavel (toda
  limpeza exige SHA/tag preservado e decisao explicita).
- Nenhum merge/promocao com suite vermelha; resultado documentado sem
  execucao anexada nao conta como verde.
- Modelo do prototipo: sintetico, fail-closed, sem efeito externo — nao
  enfraquecer silenciosamente (o caminho legado `start_run` sem policy ja
  e divida registrada, nao padrao a expandir).
- Vendor L1/L2 nao se edita a mao (exceto L3 + audit fix lockfile-only).
