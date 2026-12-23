# Contribuindo

- Branches curtas a partir de `main` (`feat/<slug>` ou `fix/<slug>`); PRs pequenos e com prazo.
- Nunca commite segredos, tokens ou arquivos `.env`.
- Gate local desta branch: `npm run verify` (estrutura + guards de encoding; `main` não tem produto nem testes próprios). Node oficial de tooling: 24 (`.nvmrc`).
- Codigo de produto: agora em `main` apos a promocao Fase 1 (merge ordinario de `mvp/local-prototype` apos suíte verde anexada; evidencia em `docs/operations/verification.md`). Gate de produto: `py -3.14 -m unittest discover -s tests -v` a partir da raiz. Nenhuma promocao adicional sem suite verde.
- Merge somente com checks verdes (revisão manual explícita do mantenedor + gates acima verdes no escopo tocado). Não edite manualmente o runtime vendorizado (`.aiox-core/`, `.agents/`, `.claude/` etc.) — ver `docs/operations/aiox-runtime.md`.
