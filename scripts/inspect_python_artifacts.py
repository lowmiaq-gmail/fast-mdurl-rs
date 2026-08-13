#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import csv
import email.parser
import hashlib
import io
from pathlib import Path, PurePosixPath
import tarfile
import zipfile


EXPECTED_NAME = "fast-mdurl-rs"
EXPECTED_VERSION = "0.1.0"
EXPECTED_SUMMARY = "Opt-in Rust-backed API replacement for mdurl"


def safe_paths(names: list[str]) -> None:
    for name in names:
        path = PurePosixPath(name)
        assert not path.is_absolute(), name
        assert ".." not in path.parts, name


def metadata_contract(raw: bytes) -> tuple[str, ...]:
    metadata = email.parser.BytesParser().parsebytes(raw)
    assert metadata["Name"] == EXPECTED_NAME
    assert metadata["Version"] == EXPECTED_VERSION
    assert metadata["Summary"] == EXPECTED_SUMMARY
    assert metadata["Requires-Python"] == ">=3.9"
    assert set(metadata.get_all("License-File", [])) == {"LICENSE"}
    assert not metadata.get_all("Requires-Dist", [])
    assert not metadata.get_all("Dynamic", [])
    return (
        metadata["Name"], metadata["Version"], metadata["Requires-Python"],
        metadata["Summary"], metadata.get_payload().replace("\r\n", "\n").rstrip("\n"),
    )


def verify_record(archive: zipfile.ZipFile, names: list[str]) -> None:
    records = [name for name in names if name.endswith(".dist-info/RECORD")]
    assert len(records) == 1, records
    rows = list(csv.reader(io.StringIO(archive.read(records[0]).decode("utf-8"))))
    assert {row[0].replace("\\", "/") for row in rows} == set(names)
    for path, encoded_hash, encoded_size in rows:
        path = path.replace("\\", "/")
        if path == records[0]:
            assert encoded_hash == encoded_size == ""
            continue
        payload = archive.read(path)
        algorithm, expected = encoded_hash.split("=", 1)
        actual = base64.urlsafe_b64encode(hashlib.new(algorithm, payload).digest())
        assert actual.rstrip(b"=").decode("ascii") == expected, path
        assert len(payload) == int(encoded_size), path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--expected-native-wheels", type=int, default=1)
    args = parser.parse_args()
    wheels = sorted(args.artifact_dir.glob("*.whl"))
    sdists = sorted(args.artifact_dir.glob("*.tar.gz"))
    assert args.expected_native_wheels > 0
    assert len(wheels) == args.expected_native_wheels, wheels
    assert len(sdists) == 1, sdists
    metadata_values = set()
    for wheel in wheels:
        with zipfile.ZipFile(wheel) as archive:
            names = archive.namelist()
            safe_paths(names)
            for expected in ("mdurl/__init__.py", "mdurl/_url.py", "mdurl/py.typed"):
                assert expected in names
            native = [name for name in names if name.startswith("mdurl/_native") and name.endswith((".so", ".pyd"))]
            assert len(native) == 1, (wheel, native)
            assert "-abi3-" in wheel.name, wheel
            assert not any("__pycache__" in name or name.endswith((".pyc", ".pyo")) or "/tests/" in name for name in names)
            metadata_names = [name for name in names if name.endswith(".dist-info/METADATA")]
            assert len(metadata_names) == 1
            metadata_values.add(metadata_contract(archive.read(metadata_names[0])))
            verify_record(archive, names)

    with tarfile.open(sdists[0], "r:gz") as archive:
        names = archive.getnames()
        safe_paths(names)
        assert not any(marker in "/" + name for name in names for marker in ("/target/", "/dist/", "/.venv/", "/.pytest_cache/", "/__pycache__/", ".egg-info/", "/benchmark.json"))
        for suffix in ("/Cargo.toml", "/Cargo.lock", "/pyproject.toml", "/src/lib.rs", "/python/mdurl/__init__.py", "/upstream/tests/test_parse.py"):
            assert any(name.endswith(suffix) for name in names), suffix
        members = [member for member in archive.getmembers() if member.name.endswith("/PKG-INFO") and len(PurePosixPath(member.name).parts) == 2]
        assert len(members) == 1
        stream = archive.extractfile(members[0])
        assert stream is not None
        metadata_values.add(metadata_contract(stream.read()))
    assert len(metadata_values) == 1, "artifact metadata differs"
    print(f"artifact audit: PASS native={len(wheels)} sdist=1")


if __name__ == "__main__":
    main()
