#!/usr/bin/env python3
"""Validate the exact candidate wheel in a real markdown-it-py consumer."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path
import statistics
import subprocess


PROBE = r"""
import hashlib
from pathlib import Path
import sys
import time

from markdown_it import MarkdownIt

name = sys.argv[1]
readme = Path(sys.argv[2])
if name == "no_links":
    document = "# Title\n\nPlain paragraph with **bold** text.\n\n- one\n- two\n" * 100
    iterations = 12
elif name == "real_readme":
    document = readme.read_text(encoding="utf-8")
    iterations = 20
else:
    document = (
        "[label](https://example.com/a%20b?q=x&z=y) "
        "<mailto:a@example.com> ![img](https://example.org/i.png)\n"
    ) * 250
    iterations = 8

renderer = MarkdownIt()
rendered = renderer.render(document)
renderer.render(document)
started = time.perf_counter_ns()
for _ in range(iterations):
    rendered = renderer.render(document)
elapsed = (time.perf_counter_ns() - started) / iterations
print(elapsed, hashlib.sha256(rendered.encode()).hexdigest(), len(document))
"""


def run_suite(python: Path, consumer_root: Path) -> str:
    completed = subprocess.run(
        [
            str(python.absolute()),
            "-m",
            "pytest",
            "-q",
            str(consumer_root / "tests"),
            "--disable-warnings",
        ],
        cwd=consumer_root,
        check=True,
        text=True,
        capture_output=True,
    )
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    return lines[-1]


def probe(python: Path, workload: str, readme: Path) -> tuple[float, str, int]:
    output = subprocess.check_output(
        [str(python.absolute()), "-c", PROBE, workload, str(readme)],
        cwd="/tmp",
        text=True,
    ).split()
    return float(output[0]), output[1], int(output[2])


def module_identity(python: Path) -> dict[str, str]:
    program = (
        "import json,mdurl; "
        "print(json.dumps({'module':mdurl.__file__, "
        "'native':getattr(getattr(mdurl, '_native', None), '__file__', '')}))"
    )
    return json.loads(
        subprocess.check_output(
            [str(python.absolute()), "-c", program], cwd="/tmp", text=True
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--oracle-python", type=Path, required=True)
    parser.add_argument("--candidate-python", type=Path, required=True)
    parser.add_argument("--consumer-root", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pairs", type=int, default=16)
    args = parser.parse_args()
    if args.pairs < 2:
        raise SystemExit("--pairs must be at least 2")

    consumer_root = args.consumer_root.resolve()
    readme = consumer_root / "README.md"
    results = {}
    for workload in ("no_links", "real_readme", "link_dense"):
        samples = {"oracle": [], "candidate": []}
        hashes = {"oracle": set(), "candidate": set()}
        characters = None
        for index in range(args.pairs):
            order = ("oracle", "candidate") if index % 2 == 0 else ("candidate", "oracle")
            for implementation in order:
                python = (
                    args.oracle_python
                    if implementation == "oracle"
                    else args.candidate_python
                )
                elapsed, digest, characters = probe(python, workload, readme)
                samples[implementation].append(elapsed)
                hashes[implementation].add(digest)
        oracle_median = statistics.median(samples["oracle"])
        candidate_median = statistics.median(samples["candidate"])
        results[workload] = {
            "characters": characters,
            "oracle_raw_ns": samples["oracle"],
            "candidate_raw_ns": samples["candidate"],
            "oracle_median_ns": oracle_median,
            "candidate_median_ns": candidate_median,
            "median_speedup": oracle_median / candidate_median,
            "output_hash_equal": hashes["oracle"] == hashes["candidate"],
        }

    pip_check = subprocess.run(
        [str(args.candidate_python.absolute()), "-m", "pip", "check"],
        cwd="/tmp",
        text=True,
        capture_output=True,
    )
    artifact = args.artifact.resolve()
    evidence = {
        "consumer": "markdown-it-py==4.2.0",
        "consumer_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=consumer_root, text=True
        ).strip(),
        "artifact": artifact.name,
        "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "pairs": args.pairs,
        "oracle_suite": run_suite(args.oracle_python, consumer_root),
        "candidate_suite": run_suite(args.candidate_python, consumer_root),
        "oracle_identity": module_identity(args.oracle_python),
        "candidate_identity": module_identity(args.candidate_python),
        "pip_check": {
            "returncode": pip_check.returncode,
            "stdout": pip_check.stdout.strip(),
            "stderr": pip_check.stderr.strip(),
        },
        "workloads": results,
    }
    if not all(item["output_hash_equal"] for item in results.values()):
        raise SystemExit("consumer output mismatch")
    if not evidence["candidate_identity"]["native"].endswith(".abi3.so"):
        raise SystemExit("candidate did not load the packaged native extension")
    args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"consumer: PASS oracle={evidence['oracle_suite']} candidate={evidence['candidate_suite']}")
    for name, result in results.items():
        print(f"{name}: {result['median_speedup']:.2f}x output_hash_equal=true")
    print(f"resolver: DISCLOSED pip_check_rc={pip_check.returncode}")


if __name__ == "__main__":
    main()
