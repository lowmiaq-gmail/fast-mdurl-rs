# Benchmark Evidence

Performance is accepted only after semantic equality and is bound to an exact
wheel SHA256. Local macOS arm64 evidence is stored in `benchmark.json` and
`consumer-benchmark.json`; the release workflow reruns the microbenchmark on
the immutable macOS arm64 wheel and attaches raw JSON to the formal release.

The verified local artifact accelerated encode, decode, and parse. The trivial
formatter remained in Python after its native crossing measured slower. In the
real `markdown-it-py==4.2.0` consumer, link-dense Markdown showed a modest gain,
while a real README and no-link control did not show a consistent gain.

These are workload-, runner-, Python-, and artifact-specific observations—not
a universal speed promise and not a claim that all Markdown rendering becomes
faster.
