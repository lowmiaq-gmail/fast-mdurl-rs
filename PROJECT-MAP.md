# Start Here

Read `PROGRESS.md`, `PROJECT.md`, this map and `AGENTS.md` before task-specific evidence and source.

## Repository Directory Map

- `PROJECT.md`: goal, scope, success and ownership.
- `PROGRESS.md`: current status and next action.
- `UPSTREAM-CONTRACT.md`: frozen upstream and compatibility surface.
- `REUSE-AUDIT.md`: BUILD/REUSE decision and prohibited duplication.
- `COMPATIBILITY.md`: validated Build Lane evidence and remaining Release gates.
- `python/mdurl/`: exact Python namespace and compatibility layer.
- `src/`: Rust/PyO3 computation core.
- `tests/`: candidate contract regressions.
- `scripts/`: differential, microbenchmark, real-consumer and artifact validation.
- `upstream/`: immutable oracle source/test snapshot.
- `.github/workflows/`: proposed packaged-wheel CI; not runtime evidence until it executes remotely.
- `dist/` and `target/`: ignored generated output; artifact hashes are recorded in `COMPATIBILITY.md`.

## Repository Intelligence

Use targeted source/test inspection for this small Rust/Python library. Actual source, packaged artifacts and runtime tests outrank generated structure summaries.

## Document Map

The top entries above route goal, status, requirements, audit and verification; do not create duplicate fact files.

## 修改路由 (Where to Change)

- public Python behavior: `python/mdurl/` plus `tests/` and full `upstream/tests/` replay;
- native computation: `src/` plus differential and benchmark scripts;
- packaging/CI: manifests, artifact inspector and `.github/workflows/`;
- current status/rules: `PROGRESS.md` / `AGENTS.md` and shared pipeline state.
