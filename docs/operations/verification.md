# Verification — autonomous-genesis-network

Dois gates distintos, nao confundir:

## Gate A — `main` (estrutural, roda hoje)

```bash
npm run verify              # estrutura + encoding + higiene git + guards de honestidade
node scripts/verify.mjs     # equivalente direto
```

Cobre: arquivos P1 obrigatorios; README mantem o ponteiro p/ a branch
`mvp/local-prototype` e a declaracao de que `main` nao e executavel; docs
vivas em UTF-8 estrito sem mojibake; `.env` nao rastreado.

**Nao cobre:** nenhum teste de produto — `main` contem `src/` e `tests/` (produto Python), mas Gate A e estritamente estrutural; os testes do produto rodam via Gate B.
Afirmar "suite verde" sem execucao anexada continua sendo falso.

## Gate B — branch `mvp/local-prototype` (produto Python, GREEN — promovida para `main` em 2026-12-23)

Comando (a partir da raiz da arvore que contem `tests/`):

```powershell
py -3.14 -m unittest discover -s tests -v
# Resultado anexado em 2026-12-23 (Python 3.14.11): Ran 15 tests — OK (skipped=1)   # 14 pass, 1 skip legitimo (T15)
```

T15 skipped por design ("requires a formal export/report contract, not implemented in I1-I4") — skip legitimo, nao e defeito.

## Gate de promocao (executado antes do merge em 2026-12-23)

1. T07 corrigido na branch (commit `8af0f64`, `ReadbackResult.exists` delegando a `reconciliation.exists`).
2. Re-execucao anexada: `Ran 15 tests ... OK (skipped=1)` (14 pass, 0 erros).
3. `git merge-tree` limpo; merge ordinario (sem squash) com diff pos-merge vazio em `.aiox-core`/espelhos.
4. Gate A (`npm run verify`) ALL OK e Gate B OK antes e apos o merge.

Promocao Fase 1 concluida em `main`. Tag de preservacao `preservation/mvp-local-prototype-2026-12-12` mantida.

Stdlib-only (unittest), zero dependencias; `pyproject.toml` da branch exige
Python >=3.14. O `RUN-I5.bat` da branch **nao** e gate aceitavel: faz
`git pull --ff-only` dentro do runner, trava o nome da branch e usa `pause`.

### Evidencia medida em 2026-12-12 (worktree temporario descartavel, Python 3.14.7)

```text
Ran 15 tests in 0.072s
FAILED (errors=1, skipped=1)        # 13 pass, 1 erro, 1 skip
test_T07_duplicate_run_and_event_identity_are_rejected ... ERROR
AttributeError: 'ReadbackResult' object has no attribute 'exists'
```

- T07 (`tests/test_i5_integrated.py`) espera
  `store.readback(second.run_id).exists == False` p/ o run duplicado
  rejeitado; `ReadbackResult` em `src/agn/persistence.py` tem apenas
  `run_id, payload, events, checksum, reconciliation` — mismatch de
  contrato teste × API.
- T15 skipped por design ("requires a formal export/report contract, not
  implemented in I1-I4") — skip legitimo, nao e defeito.
- O claim documentado nos docs I5 da branch ("15 discovered, 14 pass,
  1 skipped") **nao reproduz** neste ambiente/versao. Nao ha log de execucao
  nem CI no historico da branch que o sustente.

### Gate de promocao (obrigatorio antes de qualquer merge)

1. Ciclo de produto na branch corrige o contrato T07 (decidir semantica:
   campo `exists` explicito OU excecao/retorno distinto p/ run ausente) —
   mudanca de comportamento, fora da onda de estrutura.
2. Re-execucao anexada: `Ran 15 tests ... OK (skipped=1)` (14 pass).
3. `git merge-tree` limpo (medido limpo nesta onda, reverificar na hora).
4. Merge ordinario (sem squash) + diff pos-merge vazio em vendor.

Ate la: branch congelada e protegida pela tag
`preservation/mvp-local-prototype-2026-12-12`
(`47118ec603a0bdb069e49b2ef95bfb9402f79e6c`).

## Baseline registrada

- 2026-12-12 (raio-x): 1.516 arquivos rastreados em `main`, todos UTF-8
  estrito valido (0 BOM, 0 mojibake em bytes); index LF. Tooling Node 24
  (`.nvmrc`); produto Python exige 3.14 (pin da branch, nao deste gate).
- CI remota custom: nenhuma pre-existente neste repo (zero workflows/runs);
  `ci.yml` novo roda so o Gate A. Nao reportar "CI verde" sem run executada.
- 2026-12-13 (organizacao repo-a-repo): verify required completo (incl. `.gitattributes`/`.gitignore`/`CODEOWNERS`), `engines.node` alinhado ao pin 24 do `.nvmrc`, CI sem filtro `paths:`; `node scripts/verify.mjs` ALL OK local (HEAD base `349f48f`).
