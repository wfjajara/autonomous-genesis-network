# Segurança — autonomous-genesis-network

> `main` contém apenas vendor AIOX + governança; o código do protótipo vive
> na branch `mvp/local-prototype` (2026-12-13). Política de reporte de
> vulnerabilidade: ver `../../SECURITY.md`.

- Nada sensível em `main`: sem credenciais, sem `.env` com valores reais,
  sem dados de produção (protótipo determinístico stdlib-only).
- Invariante do protótipo: fail-closed — estado inválido interrompe em vez
  de inventar resultado (ver ARCHITECTURE.md da branch).
- Nunca commitar segredos; chaves de exemplo são placeholders vazios.
