# Changelog

## 0.1.0 — 2026-08-13

- Implement the frozen `mdurl==0.1.2` encode, decode, parse, format, constants, and `URL` contract.
- Move measured encode/decode/parse hot paths to Rust/PyO3 while retaining the faster trivial formatter in Python.
- Add complete upstream, 10,000-case differential, real `markdown-it-py==4.2.0` consumer, artifact, benchmark, and release gates.
- Disclose Python 3.9+ and resolver-identity limitations; provide an explicit rollback path.
