# Read Order

Read `PROJECT.md`, `PROGRESS.md`, `PROJECT-MAP.md`, this file, `UPSTREAM-CONTRACT.md`, `REUSE-AUDIT.md`, `COMPATIBILITY.md`, then actual source/tests.

## Source of Truth

The shared production SSOT is `../../python-rust-rewrite-pipeline/PIPELINE-STATE.json`; do not create another scheduler or completion state. Actual code, packaged artifacts and fresh tests outrank documents.

## Change Rules

Before edits, inspect relevant source and impact. Preserve the frozen upstream tree as oracle. Never modify or skip upstream tests to make the candidate pass. Benchmark only after semantic equality; remove native crossings that regress an operation. Keep Build and Release lanes independent.

## Verification

Run `cargo fmt --check`, strict Clippy, Cargo tests, candidate plus complete upstream tests, 10,000-case isolated differential, exact artifact inspection, clean wheel install and benchmark as applicable. A local pass is not CI/PyPI/GitHub Release evidence.

## Environment, Toolchain and Invocation

The working directory is this project root. Read `pyproject.toml`, `Cargo.toml`, lockfiles, CI and `README.md` for version/toolchain/invocation facts. Use project-local environments; do not change global toolchains. Secret and credential values stay outside the repository and must never be printed or persisted.

## Handoff

Do not create remotes, push, publish, tag or release without user authorization. Never read or persist credentials. Check relevant diff/status before handoff and preserve unrelated work.
