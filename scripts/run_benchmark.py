#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def measure(python: Path, workload: str, iterations: int, repeats: int, warmup: int) -> dict:
    output = subprocess.check_output([
        str(python.absolute()), str(ROOT / "scripts/benchmark_probe.py"),
        "--workload", workload, "--iterations", str(iterations),
        "--repeats", str(repeats), "--warmup", str(warmup),
    ], cwd="/tmp", text=True)
    return json.loads(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--oracle-python", type=Path, required=True)
    parser.add_argument("--candidate-python", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--iterations", type=int, default=20_000)
    parser.add_argument("--repeats", type=int, default=15)
    parser.add_argument("--warmup", type=int, default=2_000)
    args = parser.parse_args()
    results = {}
    for workload in ("encode", "decode", "parse", "format"):
        oracle = measure(args.oracle_python, workload, args.iterations, args.repeats, args.warmup)
        candidate = measure(args.candidate_python, workload, args.iterations, args.repeats, args.warmup)
        results[workload] = {
            "oracle": oracle,
            "candidate": candidate,
            "median_speedup": oracle["median_ns_per_call"] / candidate["median_ns_per_call"],
        }
    artifact = args.artifact.resolve()
    evidence = {
        "artifact": artifact.name,
        "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "iterations": args.iterations,
        "repeats": args.repeats,
        "warmup": args.warmup,
        "workloads": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    for name, result in results.items():
        print(f"{name}: {result['median_speedup']:.2f}x")
    print(f"benchmark: PASS workloads={len(results)} raw_samples={len(results) * args.repeats * 2}")


if __name__ == "__main__":
    main()
