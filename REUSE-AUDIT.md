# Reuse Audit

## Decision

`BUILD` the missing Python drop-in package, while `REUSE`/`REFERENCE` existing layers below it.

## Evidence

- PyPI returned `404` for `fast-mdurl-rs`, `mdurl-rs` and the equivalent underscore-normalized names on 2026-08-13.
- GitHub repository search for `mdurl rust` returned no repository claiming and implementing the `mdurl` Python API.
- The `url` and percent-encoding Rust ecosystems cover standards-oriented core mechanics, but do not preserve the Node-derived parser quirks, `URL` Python `NamedTuple`, public constants, exceptions and exact string output required here.
- `mdurl==0.1.2` exposes only five callable entry points plus constants/`URL`; the frozen complete suite passes `188` tests.
- PyPI Stats reported `566,437,782` downloads in the preceding month during the audit. This is adoption evidence, not proof of performance value.

## Minimum new work

- PyO3 abi3 extension for encode/decode/parse computation; retain trivial formatting in Python when the native crossing is slower.
- thin Python package preserving import paths, signatures and `URL` behavior.
- complete upstream-suite replay, isolated differential corpus, artifact inspection and benchmark after semantic equality.

## Explicit reuse

- existing pipeline completion contract, Build/Release lane scheduler and release gates;
- Maturin/PyO3 mixed-project pattern and wheel/sdist inspector from the first five rewrites;
- upstream test suite and fixtures as behavior oracle;
- standard Rust crates only where their behavior is proven compatible.

## Rejected work

- no new Orchestrator, URL protocol, tracing backend, dashboard, server, custom package registry or browser runtime;
- no claim that GitHub search, package-name availability or test collection alone proves compatibility;
- no Release Lane work before Build Lane is `READY_TO_RELEASE`.
