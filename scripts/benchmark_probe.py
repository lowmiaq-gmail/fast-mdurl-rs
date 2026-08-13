#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import statistics
import time

import mdurl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workload", choices=("encode", "decode", "parse", "format"), required=True)
    parser.add_argument("--iterations", type=int, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    parser.add_argument("--warmup", type=int, required=True)
    args = parser.parse_args()
    if args.workload == "encode":
        function = lambda: mdurl.encode("https://例.example/a path/φου?q=hello world#片段")
    elif args.workload == "decode":
        function = lambda: mdurl.decode("https://example.com/%E4%BE%8B/%CF%86%CE%BF%CF%85%20x?q=%F0%9F%91%A9")
    elif args.workload == "parse":
        function = lambda: mdurl.parse("https://user:pass@例.example:8443/a/b?q=hello#fragment")
    else:
        url = mdurl.URL("https:", True, "user:pass", "8443", "::1", "#fragment", "?q=hello", "/a/b")
        function = lambda: mdurl.format(url)
    for _ in range(args.warmup):
        function()
    samples = []
    for _ in range(args.repeats):
        start = time.perf_counter_ns()
        for _ in range(args.iterations):
            function()
        samples.append((time.perf_counter_ns() - start) / args.iterations)
    p95 = sorted(samples)[max(0, math.ceil(0.95 * len(samples)) - 1)]
    print(json.dumps({
        "raw_ns_per_call": samples,
        "median_ns_per_call": statistics.median(samples),
        "p95_ns_per_call": p95,
    }))


if __name__ == "__main__":
    main()
