from __future__ import annotations

from mdurl._native import decode as _decode
from mdurl._native import encode as _encode
from mdurl._native import parse_parts as _parse_parts
from mdurl._url import URL

__all__ = (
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
__version__ = "0.1.2"

DECODE_DEFAULT_CHARS = ";/?:@&=+$,#"
DECODE_COMPONENT_CHARS = ""
ENCODE_DEFAULT_CHARS = ";/?:@&=+$,-_.!~*'()#"
ENCODE_COMPONENT_CHARS = "-_.!~*'()"


def encode(
    string: str,
    exclude: str = ENCODE_DEFAULT_CHARS,
    *,
    keep_escaped: bool = True,
) -> str:
    # PyO3 intentionally rejects lone UTF-16 surrogate code points when
    # converting Python ``str`` to Rust ``str``. Preserve mdurl's JavaScript
    # compatibility rule by replacing only those invalid scalar values here.
    if any(0xD800 <= ord(char) <= 0xDFFF for char in string):
        string = "".join(
            "\ufffd" if 0xD800 <= ord(char) <= 0xDFFF else char for char in string
        )
    return _encode(string, exclude, keep_escaped=keep_escaped)


def decode(string: str, exclude: str = DECODE_DEFAULT_CHARS) -> str:
    return _decode(string, exclude)


def parse(url: URL | str, *, slashes_denote_host: bool = False) -> URL:
    if isinstance(url, URL):
        return url
    return URL(*_parse_parts(url, slashes_denote_host=slashes_denote_host))


def format(url: URL) -> str:
    result = ""
    result += url.protocol or ""
    result += "//" if url.slashes else ""
    result += url.auth + "@" if url.auth else ""
    if url.hostname and ":" in url.hostname:
        result += "[" + url.hostname + "]"
    else:
        result += url.hostname or ""
    result += ":" + url.port if url.port else ""
    result += url.pathname or ""
    result += url.search or ""
    result += url.hash or ""
    return result
