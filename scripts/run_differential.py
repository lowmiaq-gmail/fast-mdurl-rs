#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import random
import string
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEED = 20260813
DEFAULT_CASES = 10_000


def generate_cases(count: int) -> list[dict]:
    rng = random.Random(SEED)
    cases = [
        {"function": "encode", "value": "\ud800foo"},
        {"function": "decode", "value": "%F0%9F%91%A9"},
        {"function": "parse", "value": "//user:pass@example.com:8000/foo?x#y"},
        {
            "function": "format",
            "value": {
                "protocol": "http:", "slashes": True, "auth": None,
                "port": None, "hostname": "::1", "hash": "#a",
                "search": "?b", "pathname": "/c",
            },
        },
    ]
    safe = string.ascii_letters + string.digits + "-._~:/?#[]@!$&'()*+,;=% "
    unicode_values = ["φου", "👩", "你好", "é", "𐄀"]
    while len(cases) < count:
        lane = len(cases) % 4
        value = "".join(rng.choice(safe) for _ in range(rng.randrange(0, 80)))
        if rng.randrange(5) == 0:
            value += rng.choice(unicode_values)
        if lane == 0:
            cases.append({
                "function": "encode",
                "value": value,
                "kwargs": {
                    "exclude": rng.choice([";/?:@&=+$,-_.!~*'()#", "-_.!~*'()", "@$", ""]),
                    "keep_escaped": bool(rng.randrange(2)),
                },
            })
        elif lane == 1:
            escaped = "".join(
                "%%%02X" % rng.randrange(256) if rng.randrange(3) else rng.choice(safe)
                for _ in range(rng.randrange(0, 40))
            )
            cases.append({
                "function": "decode",
                "value": escaped,
                "kwargs": {"exclude": rng.choice([";/?:@&=+$,#", "", "%", " %"])},
            })
        elif lane == 2:
            cases.append({
                "function": "parse",
                "value": value,
                "kwargs": {"slashes_denote_host": bool(rng.randrange(2))},
            })
        else:
            optional = lambda: None if rng.randrange(4) == 0 else value[: rng.randrange(len(value) + 1)]
            cases.append({
                "function": "format",
                "value": {
                    "protocol": optional(), "slashes": bool(rng.randrange(2)),
                    "auth": optional(), "port": optional(), "hostname": optional(),
                    "hash": optional(), "search": optional(), "pathname": optional(),
                },
            })
    return cases[:count]


def run_probe(python: Path, corpus: Path, output: Path, oracle: bool) -> None:
    # Keep the venv entrypoint itself. Resolving its symlink would execute the
    # base interpreter and silently lose the installed candidate/oracle.
    command = [str(python.absolute()), str(ROOT / "scripts/probe_contract.py"), "--corpus", str(corpus), "--output", str(output)]
    if oracle:
        command.extend(["--oracle-root", str(ROOT / "upstream/src")])
    subprocess.run(command, cwd=tempfile.gettempdir(), check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--oracle-python", type=Path, required=True)
    parser.add_argument("--candidate-python", type=Path, required=True)
    parser.add_argument("--cases", type=int, default=DEFAULT_CASES)
    args = parser.parse_args()
    if args.cases < 1:
        raise SystemExit("--cases must be positive")
    with tempfile.TemporaryDirectory(prefix="fast-mdurl-diff-") as directory:
        temporary = Path(directory)
        corpus = temporary / "corpus.jsonl"
        oracle = temporary / "oracle.jsonl"
        candidate = temporary / "candidate.jsonl"
        cases = generate_cases(args.cases)
        corpus.write_text("\n".join(json.dumps(case, ensure_ascii=True, sort_keys=True) for case in cases) + "\n", encoding="utf-8")
        run_probe(args.oracle_python, corpus, oracle, True)
        run_probe(args.candidate_python, corpus, candidate, False)
        expected = oracle.read_text(encoding="utf-8").splitlines()
        actual = candidate.read_text(encoding="utf-8").splitlines()
        if expected != actual:
            for index, (left, right) in enumerate(zip(expected, actual)):
                if left != right:
                    raise AssertionError(f"differential mismatch at case {index}:\n  oracle={left}\n  candidate={right}")
            raise AssertionError(f"differential cardinality mismatch: oracle={len(expected)} candidate={len(actual)}")
        print(f"differential: PASS seed={SEED} cases={len(cases)}")


if __name__ == "__main__":
    main()
