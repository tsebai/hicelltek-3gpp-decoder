"""HiCellTek 3GPP Rel-19 ASN.1 UPER & NAS REST API client and wire-format triage CLI.

Public, zero-dependency Python client for https://decoder.hicelltek.com and
https://hicelltek.com/en/asn1-decoder/ (contains no proprietary codecs).
"""

from .cli import (
    API_BASE_URL,
    WEB_ASN1_URL_EN,
    WEB_ASN1_URL_FR,
    build_browser_share_url,
    build_decode_request,
    classify_wire_encoding,
    http_json,
    main,
    sanitize_hex_payload,
)

__version__ = "1.0.0"

__all__ = [
    "API_BASE_URL",
    "WEB_ASN1_URL_EN",
    "WEB_ASN1_URL_FR",
    "__version__",
    "build_browser_share_url",
    "build_decode_request",
    "classify_wire_encoding",
    "http_json",
    "main",
    "sanitize_hex_payload",
]
