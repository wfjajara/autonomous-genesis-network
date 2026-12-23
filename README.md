# autonomous-genesis-network

## STATUS (2026-12-23): `main` passa a conter o prototipo executavel (Fase 1)

> `main` contem o runtime AIOX vendorizado + o prototipo Python `src/agn/`
> (simulador sintetico fail-closed, incrementos I1–I5), **promovido** da branch
> `mvp/local-prototype` via merge ordinario apos a suite verde (evidencia em
> [`docs/operations/verification.md`](docs/operations/verification.md)).
> A branch `origin/mvp/local-prototype` e a tag
> `preservation/mvp-local-prototype-2026-12-12` (`47118ec`) preservam o
> historico; a branch sera aposentada apenas apos publicacao + CI verde
> (Fase 3). Plano completo em
> [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md) e
> [`backlog`](docs/operations/backlog.md).

## Suite do prototipo (Python)

```powershell
py -3.14 -m unittest discover -s tests -v
# Ran 15 tests — OK (skipped=1)   # 14 pass, 1 skip legitimo (T15)
```

Stdlib-only, zero dependencias (`pyproject.toml` exige Python >=3.14).
O `RUN-I5.bat` faz `git pull` dentro do runner, trava a branch e usa `pause` —
**nao e gate**; vira atalho de verificacao na Fase 2 (`scripts/verify.ps1`/
`verify.sh`).

## Verificacao (Gate A — estrutural)

```bash
npm run verify              # estrutura + encoding + higiene git + guards de honestidade
node scripts/verify.mjs     # equivalente direto
```

Cobre: arquivos P1 obrigatorios; encoding UTF-8 estrito; `.env` fora do git.
A CI (`.github/workflows/ci.yml`) roda so este gate; `python-tests.yml` entra
na Fase 2.

## Layout (honesto)

| Area | Conteudo |
|---|---|
| `main` (este branch) | Vendor AIOX (`.aiox-core/` 1.191 + espelhos 321) + prototipo Python `src/agn/` + `tests/test_i5_integrated.py` + docs de governanca. Fase 1 promovida. |
| `origin/mvp/local-prototype` | Historico de origem do prototipo + docs I1–I5 (preservado pela tag `preservation/mvp-local-prototype-2026-12-12`). |
| `.aiox-core/scripts/diagnostics/health-dashboard/` | Ferramenta de diagnostico do framework — nao e produto deste repo |

## Documentacao

- [Docs index](docs/README.md) · [Backlog](docs/operations/backlog.md) ·
  [Verification](docs/operations/verification.md) ·
  [Env baseline](docs/operations/env-baseline.md) ·
  [AIOX runtime](docs/operations/aiox-runtime.md)
- [Changelog](CHANGELOG.md) · [Contribuicoes](CONTRIBUTING.md) ·
  [Seguranca (reporte)](SECURITY.md)

> Convencao: `operations/` = fonte viva; `reports/` = evidencia datada
> (nao reescrever, so acrescentar novos reports). O relatorio de auditoria
> interna de 2026-12-12 foi removido da arvore publica (commit `1ea1aff`,
> "security: remove internal audit report from public tree") e vive na branch
> privada `security/private-audit-docs-2026-12-13`.
