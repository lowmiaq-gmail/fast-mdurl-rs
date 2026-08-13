# fast-mdurl-rs 0.1.0

Initial Rust-backed, opt-in API replacement for `mdurl==0.1.2`.

- Existing `import mdurl` and the frozen public API remain unchanged.
- Native abi3 wheels cover Linux x86_64/aarch64, macOS arm64/x86_64, and Windows x86_64.
- The exact release set is tested, audited, published through PyPI Trusted Publishing, reinstalled from public PyPI, checksummed, and attached to this formal release last.
- Python 3.7/3.8 and resolver-transparent replacement are not claimed; see the README for the controlled install and rollback path.

Measured performance claims are limited to `BENCHMARK.md` and the attached exact-artifact evidence.
