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

## Terminal release evidence

- repository: https://github.com/lowmiaq-gmail/fast-mdurl-rs, public `main` at `ea6f151f7a4a0f410e0014209ff15d8a0005a30c`;
- initial CI: https://github.com/lowmiaq-gmail/fast-mdurl-rs/actions/runs/31667190239, Linux/macOS/Windows and artifact jobs all passed;
- immutable release: https://github.com/lowmiaq-gmail/fast-mdurl-rs/actions/runs/31667306120, all jobs passed;
- PyPI: https://pypi.org/project/fast-mdurl-rs/0.1.0/, five abi3 wheels and one sdist;
- public reinstall: all five release lanes plus an independent clean macOS arm64 venv passed native import, API and metadata checks;
- artifact identity: the six PyPI digests equal the six formal GitHub Release assets, and every release attachment passes `SHA256SUMS`;
- formal Release-last: https://github.com/lowmiaq-gmail/fast-mdurl-rs/releases/tag/v0.1.0, non-draft/non-prerelease and targeting the exact source commit.

The PyPI public HTML page presented a browser Client Challenge during the final
Ego read-back. PyPI JSON, public-index pip installs, metadata inspection inside
the installed distribution, and five-platform workflow evidence passed; the UI
challenge is retained as a page-render caveat rather than mislabeled as a
release failure.

Status: `RELEASED` / `DONE` on 2026-08-13.
