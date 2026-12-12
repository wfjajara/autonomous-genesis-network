# AIOX runtime policy — autonomous-genesis-network

- **Versao instalada (so em `main`):** 5.4.1 (`project-development`),
  commit `fd9a8d0` (2026-12-11); skills sincronizadas em `77c92ad`.
- **Fonte:** Synkra AIOX (`aiox-core install --quiet --merge` + sync global).
- **Modelo:** snapshot copiado — 1.191 arquivos em `.aiox-core/` + 321
  espelhos (`.claude/`, `.agents/`, `.codex/`, `.cursor/`, `.gemini/`,
  `.antigravity/`, `.kimi/`, `.github/agents/`); fonte unica: `.aiox-core`.
- **Nuance de arvore:** a branch `mvp/local-prototype` forkou do commit
  inicial `f431df3`, **antes** do install — sua arvore nao tem vendor
  nenhum (18 arquivos proprios Python/docs). Os conjuntos sao disjuntos;
  o merge gateado nao colide com o runtime.
- **Politica:** nao editar manualmente artefatos gerados do runtime;
  atualizar via AIOX. Conteudo proprio vai em `docs/`, `scripts/`,
  `.github/workflows/` e (pos-merge) `src/`/`tests/` proprios.
- **Excecao L3 padronizada (2026-12-12):** `core-config.yaml` neste Windows —
  `docker_mcp: false`, `coderabbit_integration: false`.
- **Verificacao:** `type .aiox-core\version.json` (Windows) / conferir
  `version` e `mode`.
- **Deps do snapshot:** `.aiox-core` prod 1 high + 2 moderate (alertas GH:
  26); health-dashboard 1 critical so em dev (prod-only 3). Remediacao via
  upgrade do snapshot ou `dependabot.yml` agrupado (criado nesta onda),
  nunca edicao manual de lock sem teste. Sem manifesto de produto em `main`.
