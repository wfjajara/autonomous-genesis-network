# autonomous-genesis-network

> **STATUS (2026-12-12): `main` NAO contem produto executavel.**
> Esta branch default contem apenas o runtime AIOX vendorizado e a
> governanca documental. O unico codigo de produto do repo — o prototipo
> local deterministico `src/agn/` (simulador sintetico fail-closed,
> incrementos I1–I5) — vive na branch remota
> **`origin/mvp/local-prototype`** (`47118ec603a0bdb069e49b2ef95bfb9402f79e6c`),
> preservada tambem pela tag `preservation/mvp-local-prototype-2026-12-12`.
> Ver [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)
> (opcoes A/B/C e plano faseado) e o
> [`backlog`](docs/operations/backlog.md).

## Trabalhando neste repo (worktree-first)

Trabalhe a partir de um worktree dedicado (branch propria a partir de `origin/mvp/local-prototype`), nao direto no checkout de `main`:

```powershell
git worktree add ../autonomous-genesis-network-wt -b trabalho/<tema> origin/mvp/local-prototype
```

`main` fica como placeholder de governanca; a promocao do prototipo segue o plano faseado em `docs/architecture/ARCHITECTURE.md` e a suite da branch deve estar verde antes de qualquer merge.

## Estado dos testes do prototipo (gate VERMELHO)

A promocao da branch p/ `main` esta **bloqueada por teste vermelho**,
medido nesta onda (Python 3.14.7, worktree temporario da branch):

```text
py -3.14 -m unittest discover -s tests -v
Ran 15 tests — FAILED (errors=1, skipped=1)   # 13 pass
test_T07_duplicate_run_and_event_identity_are_rejected ... ERROR
  AttributeError: 'ReadbackResult' object has no attribute 'exists'
```

O resultado documentado nos docs I5 da branch ("14 pass, 1 skipped") **nao
reproduz**: T07 espera `readback(run).exists == False` p/ run rejeitado, mas
`ReadbackResult` nao tem campo `exists` — mismatch de contrato entre teste e
`src/agn/persistence.py`. Corrigir (decidir a semantica) e trabalho de
produto na branch; merge so depois de suíte verde (14 pass + 1 skip T15).
Detalhes em [`docs/operations/verification.md`](docs/operations/verification.md).

## Como rodar a suite do prototipo (na branch)

```powershell
git checkout mvp/local-prototype   # ou worktree temporario a partir de origin/mvp/local-prototype
py -3.14 -m unittest discover -s tests -v
```

Stdlib-only, zero dependencias (`pyproject.toml` da branch exige Python
>=3.14). Nao use `RUN-I5.bat` como gate: ele faz `git pull` dentro do runner.

## Layout (honesto)

| Area | Conteudo |
|---|---|
| `main` (este branch) | Runtime AIOX vendorizado (`.aiox-core/` 1.191 + espelhos 321) + docs de governanca. **Sem `src/`, sem testes, sem entrypoint.** |
| `origin/mvp/local-prototype` | Prototipo Python `src/agn/` + `tests/test_i5_integrated.py` + docs I1–I5. Simulador single-process: sem rede, agentes, CLI/API/UI ou execucao real de tarefas |
| `.aiox-core/scripts/diagnostics/health-dashboard/` | Ferramenta de diagnostico do framework — nao e produto deste repo |

## Verificacao desta branch (estrutural)

```bash
npm run verify    # estrutura + encoding + .env fora do git (sem testes de produto em main)
```

## Documentacao

- [Docs index](docs/README.md) · [Backlog](docs/operations/backlog.md) ·
  [Verification](docs/operations/verification.md) ·
  [Env baseline](docs/operations/env-baseline.md) ·
  [AIOX runtime](docs/operations/aiox-runtime.md)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) ·
  [Security (reporte)](SECURITY.md)
