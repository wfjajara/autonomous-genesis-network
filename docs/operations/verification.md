# Verification — autonomous-genesis-network

Dois gates distintos, nao confundir:

## Gate A — `main` (estrutural, roda hoje)

```bash
npm run verify              # estrutura + encoding + higiene git + guards de honestidade
node scripts/verify.mjs     # equivalente direto
```

Cobre: arquivos P1 obrigatorios; README mantem o ponteiro p/ a branch
`mvp/local-prototype` e documenta que `main` agora contem o prototipo promovido; docs
vivas em UTF-8 estrito sem mojibake; `.env` nao rastreado.

**Nao cobre:** nenhum teste de produto — Gate A e estritamente estrutural; os testes do produto rodam via Gate B.

---

## Gate B — `main` (produto Python, GREEN — promovido em Fase 1, gates cross-platform Fase 2)

Comando (a partir da raiz do repositorio):

```powershell
# Windows
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1

# POSIX / Git Bash / WSL
bash scripts/verify.sh

# Direto (qualquer plataforma)
py -3.14 -m unittest discover -s tests -v
```

Resultado anexado em 2026-12-23 (Python 3.14.11): `Ran 15 tests — OK (skipped=1)` (14 pass, 1 skip legitimo T15).

T15 skipped por design ("requires a formal export/report contract, not implemented in I1-I4") — skip legitimo, nao e defeito.

### Artefatos da Fase 2 (gates cross-platform + CI)

| Artefato | Descricao |
|---|---|
| `scripts/verify.ps1` | Gate B Windows: sem `git pull`, sem branch-lock, sem `pause`; descobre `py -3.14`/`python` |
| `scripts/verify.sh` | Gate B POSIX: equivalente portavel; variavel `PYTHON` opcional |
| `pyproject.toml` | `[build-system]` + `setuptools.find: where=["src"]`; `pip install -e .` funcional; import fora do repo ok |
| `.github/workflows/python-tests.yml` | CI cross-platform: ubuntu-24.04 + windows-2022 × Python 3.14 (setup-python@v6); primeiro run verde = marco de evidencia reproduzivel |

### Gate de promocao (executado antes do merge em 2026-12-23)

1. T07 corrigido na branch (commit `8af0f64`, `ReadbackResult.exists` delegando a `reconciliation.exists`).
2. Re-execucao anexada: `Ran 15 tests ... OK (skipped=1)` (14 pass, 0 erros).
3. `git merge-tree` limpo; merge ordinario (sem squash) com diff pos-merge vazio em `.aiox-core`/espelhos.
4. Gate A (`npm run verify`) ALL OK e Gate B OK antes e apos o merge.

Promocao Fase 1 concluida em `main`. Tag de preservacao `preservation/mvp-local-prototype-2026-12-12` mantida.

---

## Baseline registrada

- 2026-12-12 (raio-x): 1.516 arquivos rastreados em `main`, todos UTF-8 estrito valido (0 BOM, 0 mojibake em bytes); index LF. Tooling Node 24 (`.nvmrc`); produto Python exige 3.14 (pin da branch, nao deste gate).
- CI remota custom: nenhuma pre-existente neste repo (zero workflows/runs); `ci.yml` roda so Gate A; `python-tests.yml` roda Gate B cross-platform.
- 2026-12-13: verify required completo (incl. `.gitattributes`/`.gitignore`/`CODEOWNERS`), `engines.node` alinhado ao pin 24 do `.nvmrc`, CI sem filtro `paths:`; `node scripts/verify.mjs` ALL OK local.
- 2026-12-23: Fase 1 merge + Fase 2 gates instalados; `npm run verify` ALL OK; `py -3.14 -m unittest discover -s tests -v` OK (skipped=1); `pip install -e .` + import externo OK.
