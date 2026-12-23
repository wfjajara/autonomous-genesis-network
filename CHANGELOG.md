# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This repository has no tags or releases yet (the preservation tag is not a
release); entries below are seeded from git history headlines only.

## [Unreleased]

### Added
- Structure wave (P0/P1 adapted to a two-tree reality): docs index,
  operations docs (backlog with corrigendum + review, verification with the
  measured RED branch gate, env-baseline, aiox-runtime), architecture doc
  (options A/B/C and gated phases 0-4), formal 2026-12-12 inventory/audit/
  review report, CHANGELOG, LICENSE, SECURITY.md + CONTRIBUTING.md +
  `.github/CODEOWNERS` (all absent before), .editorconfig/.nvmrc/
  .gitattributes, `scripts/verify.mjs` structural gate (incl. honesty guards
  pointing at the product branch), minimal tooling `package.json`,
  `.github/workflows/ci.yml`, `.github/dependabot.yml`.
- Preservation tag `preservation/mvp-local-prototype-2026-12-12` =
  `47118ec603a0bdb069e49b2ef95bfb9402f79e6c` pushed before the wave; the
  product branch itself was NOT merged or deleted until the gate was green.
- Promotion Fase 1: branch `mvp/local-prototype` merged into `main` via
  ordinary (non-squash) merge `3581e09` after T07 fix (`ReadbackResult.exists`
  delegating to `reconciliation.exists`, branch commit `8af0f64`) and attached
  green suite (`Ran 15 tests — OK (skipped=1)`). Tag preserved.
- Gate A structural verify updated: README keeps pointer to `mvp/local-prototype`
  and documents that `main` now holds the promoted prototype; Gate B Python
  suite runs on `main` and is green.

### Changed
- README rewritten honestly: `main` declares it contains no executable
  product, points at `origin/mvp/local-prototype`, and records the branch
  suite's real measured result (15 tests: 13 pass, T07 ERROR, T15 skipped).
- Backlog: branch severity corrected BAIXA → CRITICA (it is the only copy
  of the product); dated snapshot notes added without rewriting history.

### Fixed
- `.env.example` annotated as vendor template (own code on both trees uses
  zero env vars; 18-key classification in env-baseline).
- `.gitignore`: `.env.*` (except example), credential files, Python caches
  (`__pycache__/`, `*.pyc`, `.pytest_cache/`, `.venv/`), `coverage/`.
- `core-config.yaml` Windows settings (docker_mcp/coderabbit off).

### Known limitations (tracked in docs/operations/backlog.md)
- Promotion of `mvp/local-prototype` to `main` is BLOCKED by red gate T07
  (`ReadbackResult.exists` contract mismatch) — product fix in its own cycle.
- No CI existed in this repo before this wave; structural CI only so far.
- Vendored Dependabot alerts remain (triage pending; non-breaking audit fix
  in its own commit).
