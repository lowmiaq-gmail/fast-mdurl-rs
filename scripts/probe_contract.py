#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def normalize(value):
    if isinstance(value, tuple) and hasattr(value, "_fields"):
        return {name: normalize(getattr(value, name)) for name in value._fields}
    return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle-root", type=Path)
    args = parser.parse_args()
    if args.oracle_root:
        sys.path.insert(0, str(args.oracle_root.resolve()))

    import mdurl

    lines = []
    for raw in args.corpus.read_text(encoding="utf-8").splitlines():
        case = json.loads(raw)
        function = getattr(mdurl, case["function"])
        try:
            if case["function"] == "format":
                result = function(mdurl.URL(**case["value"]))
            else:
                result = function(case["value"], **case.get("kwargs", {}))
            record = {"ok": True, "value": normalize(result)}
        except Exception as error:  # evidence includes exact public exception
            record = {
                "ok": False,
                "exception": type(error).__name__,
                "message": str(error),
            }
        lines.append(json.dumps(record, ensure_ascii=True, sort_keys=True))
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
