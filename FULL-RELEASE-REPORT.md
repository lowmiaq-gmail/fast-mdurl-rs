# Full Release Report

Target release: `0.1.0`.

## Build Lane evidence

- Rust fmt, clippy with `-D warnings`, and tests: PASS.
- exact installed candidate plus complete frozen upstream suite: PASS (`191 passed`).
- isolated Oracle/Candidate differential: PASS (`seed=20260813`, `10,000` cases).
- exact local wheel/sdist metadata, RECORD, path, license, and debris audit: PASS.
- real consumer `markdown-it-py==4.2.0`: Oracle and Candidate each `981 passed`; output hashes match.
- benchmark raw samples bind to the exact local wheel; claims are workload-specific.

## Release Lane contract

The formal workflow must build five abi3 wheels and one sdist, test the exact
artifacts, audit the immutable set, publish through PyPI Trusted Publishing,
reinstall from public PyPI on all five platforms, inspect metadata/README, and
create the checksummed GitHub Release last. Until all required read-backs pass,
the target is `PARTIAL`, never `DONE`.

Status at artifact authoring: `READY_TO_RELEASE`.
