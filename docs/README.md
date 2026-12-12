# Docs index — autonomous-genesis-network

> Estado honesto: `main` nao contem produto executavel (runtime AIOX
> vendorizado + governanca). O prototipo Python vive na branch
> `origin/mvp/local-prototype` — ver README raiz e verification.md.

## Operacao / status
- [Backlog / pendencias](operations/backlog.md) (inclui corrigendum 2026-12-12)
- [Verification (gate estrutural + gate VERMELHO da branch)](operations/verification.md)
- [Environment baseline](operations/env-baseline.md)
- [AIOX runtime policy](operations/aiox-runtime.md)

## Arquitetura
- [Architecture](architecture/ARCHITECTURE.md) — opcoes A/B/C, plano em
  fases 0-4 e invariantes. A promocao da branch esta bloqueada pelo gate
  vermelho T07 ate decisao/correcao em ciclo de produto.

## Reports (historicos, ponto-no-tempo)
- [Review 2026-12-12 — inventario/auditoria/revisao](reports/REVIEW-2026-12-12-INVENTORY-AUDIT.md)

## Fora de docs/
- [SECURITY (reporte de vulnerabilidade)](../SECURITY.md) — politica de reporte;
  nao confundir com modelo de ameacas.
- [CHANGELOG](../CHANGELOG.md) · [CONTRIBUTING](../CONTRIBUTING.md)
- Aviso: `.aiox-core/` e espelhos sao runtime vendorizado (L1/L2) apenas em
  `main`; a branch MVP nao contem vendor. Nao editar a mao.

> Convencao: `operations/` = fonte viva; `reports/` = evidencia datada
> (nao reescrever, so acrescentar novos reports).
