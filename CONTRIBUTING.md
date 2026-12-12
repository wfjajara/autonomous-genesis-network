# Contribuindo

- Branches curtas a partir de `main` (`feat/<slug>` ou `fix/<slug>`); PRs pequenos e com prazo.
- Nunca commite segredos, tokens ou arquivos `.env`.
- Gate local desta branch: `npm run verify` (estrutura + guards de encoding; `main` não tem produto nem testes próprios). Node oficial de tooling: 24 (`.nvmrc`).
- Codigo de produto (hoje so na branch `mvp/local-prototype`): gate e `py -3.14 -m unittest discover -s tests -v` a partir da raiz da branch — **vermelho conhecido em T07** (ver `docs/operations/verification.md`); nenhuma promocao p/ `main` sem suite verde.
- Merge somente com checks verdes (revisão manual explícita do mantenedor + gates acima verdes no escopo tocado). Não edite manualmente o runtime vendorizado (`.aiox-core/`, `.agents/`, `.claude/` etc.) — ver `docs/operations/aiox-runtime.md`.
