# Upstream Contract

## Frozen source

- package: `mdurl`
- version: `0.1.2`
- repository: `https://github.com/executablebooks/mdurl`
- tag: `0.1.2`
- peeled commit: `596bf1c8752de45fa576a52c315d6d8cc5bb1a4e`
- PyPI sdist: `mdurl-0.1.2.tar.gz`
- PyPI sdist SHA256: `bb413d29f5eea38f31dd4754dd7377d4465116fb207585f97bf925588687c1ba`
- upstream Python support: `>=3.7`; Candidate support is intentionally narrower at `>=3.9` / `abi3-py39` and must not claim Python 3.7/3.8 compatibility
- upstream license: MIT; preserved at `upstream/LICENSE`

## Public compatibility surface

- import path: `mdurl`
- module compatibility version: `mdurl.__version__ == "0.1.2"`; distribution version remains independently versioned as `fast-mdurl-rs==0.1.0`.
- public names: `decode`, `DECODE_DEFAULT_CHARS`, `DECODE_COMPONENT_CHARS`, `encode`, `ENCODE_DEFAULT_CHARS`, `ENCODE_COMPONENT_CHARS`, `format`, `parse`, `URL`
- `URL` stays a Python `NamedTuple` with the same field order, tuple behavior, repr and equality semantics.
- `encode` and `decode` preserve percent-escape casing, malformed UTF-8 replacement behavior, surrogate handling, keyword-only `keep_escaped`, and caller-provided exclude strings.
- `parse` preserves `slashes_denote_host`, Python `TypeError` boundaries, and identity when the input already is a `URL`.
- `format` preserves falsey-field and IPv6 bracket behavior.

## Behavior evidence

- exact tagged checkout: `188 passed` on CPython 3.14.3 using `uv run --isolated --with-requirements tests/requirements.txt pytest -q`.
- the copied `upstream/` tree is the oracle snapshot. Candidate tests must execute this complete suite against the installed candidate, not against the oracle module.

## Scope and non-goals

- Rust owns encode/decode/parse computation. Python keeps the public `URL` class, converts parser results, and retains the trivial `format` concatenation because a measured Rust call was slower than the original.
- The V0 does not invent a new URL standard, network client, browser integration, database, service or CLI.
- The mature Rust URL ecosystem is reference/reusable implementation material, not a drop-in: its normalization differs from the Node-derived `mdurl` contract. Exact upstream behavior wins.
- Build Lane may proceed fully without GitHub/PyPI authentication. Remote repository creation, upload, tag and release stay in the independent Release Lane.
