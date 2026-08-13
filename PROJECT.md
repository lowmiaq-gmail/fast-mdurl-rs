# Project Goal

Provide an opt-in Rust-backed replacement for the frozen `mdurl==0.1.2` Python API, with complete behavior evidence and measurable value in a real consumer.

## Current Scope

- Preserve the `mdurl` namespace, functions, constants, signatures, errors and `URL` type.
- Accelerate encode, decode and parse; retain Python where a native boundary is not beneficial.
- Produce packaged-wheel, differential, benchmark and release evidence through the existing Python→Rust production pipeline.
- Validate a real downstream and document the distribution-name/resolver boundary, installation and rollback path.

## Non-goals

- No new URL protocol, browser, network client, server, dashboard or parallel Orchestrator.
- No public compatibility claim for versions other than the frozen upstream version.
- No remote repository, upload, tag or release without the user-controlled Release Lane.

## Success Criteria

`UPSTREAM-CONTRACT.md` defines behavior; `COMPATIBILITY.md` records Build evidence; the shared `PIPELINE-STATE.json` alone decides `READY_TO_RELEASE` and `DONE`.

## Ownership

The user owns remote repository creation, merge and release authorization. Agents may perform local Build Lane work and must keep remote release operations gated.

## Source of Truth

- requirements: `UPSTREAM-CONTRACT.md`
- architecture/routing: `PROJECT-MAP.md`
- verification: `COMPATIBILITY.md` plus executable tests/scripts
- current batch status: `../../python-rust-rewrite-pipeline/PIPELINE-STATE.json`
