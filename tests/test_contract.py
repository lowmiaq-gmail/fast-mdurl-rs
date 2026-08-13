from __future__ import annotations

import inspect
import importlib.util
from pathlib import Path
from unittest.mock import patch

import mdurl


def test_public_surface_and_signatures() -> None:
    assert mdurl.__version__ == "0.1.2"
    assert mdurl.__all__ == (
        "decode",
        "DECODE_DEFAULT_CHARS",
        "DECODE_COMPONENT_CHARS",
        "encode",
        "ENCODE_DEFAULT_CHARS",
        "ENCODE_COMPONENT_CHARS",
        "format",
        "parse",
        "URL",
    )
    assert str(inspect.signature(mdurl.encode)) == (
        "(string: 'str', exclude: 'str' = \";/?:@&=+$,-_.!~*'()#\", *, "
        "keep_escaped: 'bool' = True) -> 'str'"
    )
    assert "slashes_denote_host" in str(inspect.signature(mdurl.parse))


def test_url_identity_contract() -> None:
    url = mdurl.URL("http:", True, None, None, "example.com", None, None, "")
    assert mdurl.parse(url) is url
    assert mdurl.format(url) == "http://example.com"


def test_differential_probe_keeps_virtualenv_entrypoint(tmp_path: Path) -> None:
    script = Path(__file__).parents[1] / "scripts" / "run_differential.py"
    spec = importlib.util.spec_from_file_location("run_differential_under_test", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    python = tmp_path / "venv" / "bin" / "python"
    corpus = tmp_path / "corpus"
    output = tmp_path / "output"
    with patch.object(module.subprocess, "run") as run:
        module.run_probe(python, corpus, output, False)
    assert run.call_args.args[0][0] == str(python.absolute())
