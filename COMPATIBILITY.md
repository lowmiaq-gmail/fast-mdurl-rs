# Compatibility Evidence

## Verdict

Build Lane: `PASS`. Release Lane: `PASS`. Overall verdict: `DONE`.

## Frozen behavior

- upstream: `mdurl==0.1.2`, tag `0.1.2`, commit `596bf1c8752de45fa576a52c315d6d8cc5bb1a4e`;
- upstream sdist SHA256: `bb413d29f5eea38f31dd4754dd7377d4465116fb207585f97bf925588687c1ba`;
- exact tagged suite against clean installed candidate wheel: `188` upstream tests plus `3` candidate contract tests, all passed;
- deterministic isolated oracle/candidate differential: seed `20260813`, `10,000` cases, zero mismatch;
- compatibility covers public names/signatures, `URL` tuple identity/equality/repr, percent encoding/decoding, malformed UTF-8 replacement, lone surrogates, host/auth/port/IPv6 parsing, falsey fields and exceptions.

## Rust and Python boundary

- Rust: encode, decode and parse computation.
- Python: exact `URL` `NamedTuple`, parser result construction, surrogate pre-normalization required by PyO3, and trivial `format` concatenation.
- A first benchmark showed Rust `format` at `0.63x`; that crossing was deleted. The final benchmark keeps per-operation numbers in external `benchmark.json` so the packaged evidence document remains stable.

## Final local evidence

- `cargo fmt --check`: PASS.
- `cargo clippy --all-targets --all-features -- -D warnings`: PASS.
- `cargo test`: PASS.
- exact wheel/sdist inspector: PASS, `native=1 sdist=1`; wheel RECORD, metadata, safe paths and forbidden bytecode/tests checked.
- clean environment: `191 passed`.
- benchmark evidence: external `benchmark.json` retains 160 raw samples with median and p95 for each operation and binds them to the exact wheel SHA256.
- exact artifact hashes are recorded externally in the shared `PIPELINE-STATE.json`; they are not embedded here because this file is part of the sdist and self-hashing would be unstable.

## Real consumer and adoption evidence

- consumer: `markdown-it-py==4.2.0`, tag `v4.2.0`, commit `36c5f547144df2d01970a5792d68c71a3380b227`;
- the same complete downstream suite passed with Oracle and the exact Candidate wheel: `981 passed` in each environment;
- Candidate identity was read back from `mdurl._native.abi3.so`; rendered-output SHA256 values matched for all benchmark workloads;
- alternating Oracle/Candidate process pairs cover a real README, link-dense Markdown and a no-link control; exact raw samples, medians and the immutable wheel hash live in external `consumer-benchmark.json` so this packaged document does not create a self-referential artifact;
- distribution-level limitation: after removing `mdurl` and installing `fast-mdurl-rs`, downstream tests pass but `pip check` reports `markdown-it-py 4.2.0 requires mdurl, which is not installed` because resolver identity is distribution-name based;
- Python-version limitation: Candidate is `abi3-py39` and requires Python `>=3.9`; frozen upstream supports `>=3.7`, so Python 3.7/3.8 are explicitly unsupported rather than claimed compatible;
- value verdict: URL micro-operations and link-dense consumers benefit, while typical/control Markdown has no demonstrated consistent gain; this is not a general Markdown accelerator.
- adoption verdict: usable as a documented, reversible opt-in API replacement; not resolver-transparent. Upstream optional-backend integration is preferred for broad adoption and remains unproven/unsubmitted.

The local evidence above is macOS arm64. Release run `31667306120` additionally
passed the exact packaged artifact, differential and public-index install gates
on Linux x86_64/aarch64, macOS arm64/x86_64, and Windows x86_64. The immutable
PyPI set and GitHub Release assets have identical SHA256 digests.
