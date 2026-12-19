#!/usr/bin/env python3
"""
asn1-uper-3gpp-cli.py : Python CLI & REST client for 3GPP ASN.1 UPER & NAS decoding (Rel-19).

Parses 2G, 3G UMTS (TS 25.331), 4G LTE / NB-IoT / C-V2X (TS 36.331), and 5G NR (TS 38.331)
ITU-T X.691 ASN.1 UPER bitstreams and 3GPP NAS TLV (TS 24.008 / 24.301 / 24.501) frames
into XER XML and JSON via the HiCellTek 3GPP Decoder REST API, with zero pip dependencies.

Interactive browser decoder (3 free decodes / 24h, no signup, no .asn1 schema upload):
  - English : https://hicelltek.com/en/asn1-decoder/
  - Francais: https://hicelltek.com/decodeur-asn1-uper/
  - Technical guide (ASN.1 UPER vs X.509 BER/DER):
    https://hicelltek.com/en/blog/asn1-uper-vs-ber-der-parser-decode-3gpp-hex-online/
  - API keys & 30-day Prepaid Pro Pass (EUR 39, no auto-renewal):
    https://hicelltek.com/en/decoder/pricing/

License: MIT (public REST client & wire-format triage helper; contains no proprietary codecs).
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

API_BASE_URL = "https://decoder.hicelltek.com"
WEB_ASN1_URL_EN = "https://hicelltek.com/en/asn1-decoder/"
WEB_ASN1_URL_FR = "https://hicelltek.com/decodeur-asn1-uper/"


def sanitize_hex_payload(raw: str) -> Tuple[str, str]:
    """Strip Wireshark byte offsets, 0x prefixes, spaces, or Base64 wrappers into uppercase hex."""
    text = raw.strip()
    if not text:
        raise ValueError("Empty payload.")

    if re.search(r"-----BEGIN\s+[A-Z0-9\s]+-----", text, re.IGNORECASE):
        raise ValueError(
            "PEM certificate/key detected (ITU-T X.690 BER/DER, not 3GPP ASN.1 UPER). "
            "Use 'openssl asn1parse' for X.509 certificates."
        )

    # Wireshark hex dump lines: "0000   10 09 28 8e 8b a6   ..(... "
    ws_lines = [ln for ln in text.splitlines() if ln.strip()]
    ws_bytes: List[str] = []
    is_ws = len(ws_lines) >= 1
    for ln in ws_lines:
        m = re.match(r"^\s*[0-9A-Fa-f]{4,8}:?\s+((?:[0-9A-Fa-f]{2}\s+)+?[0-9A-Fa-f]{2})(?:\s{2,}.*)?$", ln)
        if not m:
            is_ws = False
            break
        ws_bytes.append(re.sub(r"\s+", "", m.group(1)))
    if is_ws and ws_bytes:
        return "".join(ws_bytes).upper(), "wireshark"

    # Pure Base64 check (only when string is non-hex Base64)
    compact = re.sub(r"\s+", "", text).strip("'\"")
    if (
        len(compact) >= 4
        and len(compact) % 4 == 0
        and re.fullmatch(r"[A-Za-z0-9+/]+=*", compact)
        and not re.fullmatch(r"[0-9A-Fa-f]+", compact)
    ):
        decoded = base64.b64decode(compact, validate=True)
        if len(decoded) >= 2:
            return decoded.hex().upper(), "base64"

    cleaned = re.sub(r"0[xX]|\\[xX]", "", text)
    cleaned = re.sub(r"[\s,:;\-\|\[\]\{\}\(\)\"']+", "", cleaned).upper()
    if not cleaned or not re.fullmatch(r"[0-9A-F]+", cleaned):
        raise ValueError("Payload contains non-hexadecimal characters.")
    if len(cleaned) % 2 != 0:
        raise ValueError(f"Odd number of hex nibbles ({len(cleaned)}). Check for a missing leading zero.")
    return cleaned, "hex"


def classify_wire_encoding(hex_str: str) -> Dict[str, str]:
    """Fast byte-0 heuristic separating X.509 BER/DER, 5GS/EPS NAS TLV, APER, and 3GPP RRC UPER."""
    byte_len = len(hex_str) // 2
    b0 = hex_str[:2]
    b1 = hex_str[2:4] if byte_len >= 2 else ""

    if b0 == "30" and b1 in {"81", "82", "83"} and byte_len >= 48:
        return {
            "encoding": "ITU-T X.690 ASN.1 BER/DER (likely X.509 / PKCS / CMS)",
            "is_3gpp_l3": "no",
            "advice": (
                f"Starts with 30 {b1}... (byte-aligned TLV SEQUENCE). "
                "3GPP RRC uses unaligned ITU-T X.691 UPER with zero tags. "
                "Inspect X.509 DER with 'openssl asn1parse', or read: "
                "https://hicelltek.com/en/blog/asn1-uper-vs-ber-der-parser-decode-3gpp-hex-online/"
            ),
        }

    if b0 == "7E" and b1 in {"00", "01", "02", "03", "04"} and byte_len >= 4:
        return {
            "encoding": "3GPP TS 24.501 5GS NAS (byte-aligned TLV, non-ASN.1)",
            "is_3gpp_l3": "yes",
            "suggested_tech": "5G",
            "suggested_protocol": "NAS",
            "advice": "Select technology=5G, protocol=NAS, release=auto.",
        }

    if re.match(r"^(?:07(?:4[1-9A-F]|5[0-6]|6[0-9A-D])|[1-4]7[0-9A-F]{10}07)", hex_str):
        return {
            "encoding": "3GPP TS 24.301 LTE EPS NAS (byte-aligned TLV, non-ASN.1)",
            "is_3gpp_l3": "yes",
            "suggested_tech": "4G",
            "suggested_protocol": "NAS",
            "advice": "Select technology=4G, protocol=NAS, release=auto.",
        }

    return {
        "encoding": "Candidate 3GPP ASN.1 UPER bitstream (ITU-T X.691, TS 38.331 / TS 36.331 / TS 25.331)",
        "is_3gpp_l3": "yes",
        "advice": (
            "UPER carries no wire tags: supply technology (5G/4G/3G), logical channel or standalone "
            "ASN.1 container (or AUTO), and 3GPP Release (12..19)."
        ),
    }


def build_browser_share_url(
    hex_str: str,
    tech: str,
    protocol: str,
    channel: Optional[str],
    release: str,
    direction: Optional[str],
    lang: str = "en",
) -> str:
    """Build a client-only #share= permalink that pre-fills the online ASN.1 UPER parser."""
    rel_val: Any = "auto" if protocol == "NAS" or release.lower() == "auto" else int(release)
    share_obj = {
        "v": 1,
        "t": tech,
        "p": protocol,
        "c": "" if protocol == "NAS" or not channel or channel.upper() == "AUTO" else channel,
        "r": rel_val,
        "d": "" if not direction or direction.upper() in {"AUTO", "BOTH"} else direction.upper(),
        "h": hex_str,
    }
    raw = json.dumps(share_obj, separators=(",", ":")).encode("utf-8")
    b64u = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    base = WEB_ASN1_URL_FR if lang == "fr" else WEB_ASN1_URL_EN
    return f"{base}#share={b64u}"


def http_json(method: str, path: str, api_key: Optional[str] = None, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = f"{API_BASE_URL}{path}"
    headers = {
        "Accept": "application/json",
        "User-Agent": "hicelltek-asn1-uper-3gpp-cli/1.0 (+https://hicelltek.com/en/asn1-decoder/)",
        "X-HCT-Decoder-Contract": "v2",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    data: Optional[bytes] = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body, separators=(",", ":")).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raw_err = err.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw_err)
            parsed["_http_status"] = err.code
            return parsed
        except json.JSONDecodeError:
            raise RuntimeError(f"HTTP {err.code}: {raw_err}") from err


def cmd_list_channels(tech_filter: Optional[str]) -> int:
    data = http_json("GET", "/api/capabilities")
    caps: List[Dict[str, Any]] = data.get("capabilities") or []
    if tech_filter:
        caps = [c for c in caps if str(c.get("technology", "")).upper() == tech_filter.upper()]

    print(f"HiCellTek 3GPP ASN.1 UPER & NAS Catalog ({len(caps)} entries shown)")
    print(f"Capabilities SHA-256: {data.get('capabilities_sha256', 'n/a')}")
    print(f"Online UPER Parser  : {WEB_ASN1_URL_EN}\n")
    print(f"{'TECH':<5} {'PROTO':<5} {'CHANNEL / ROOT':<42} {'DIR':<5} {'ASN.1 TYPE':<34} {'RELEASES'}")
    print("-" * 112)
    for item in caps:
        tech = str(item.get("technology", ""))
        proto = str(item.get("protocol", ""))
        ch_obj = item.get("channel") if isinstance(item.get("channel"), dict) else {}
        name = str(ch_obj.get("name") or ("NAS" if proto == "NAS" else "-"))
        direction = str(ch_obj.get("direction") or "BOTH")
        asn1_type = str(ch_obj.get("asn1_type") or ("TLV (" + str(item.get("release_3gpp", "")) + ")" if proto == "NAS" else "-"))
        min_r = ch_obj.get("minimum_release")
        max_r = ch_obj.get("maximum_release")
        rel_str = f"Rel-{min_r}..Rel-{max_r}" if min_r and max_r else "Auto"
        print(f"{tech:<5} {proto:<5} {name:<42} {direction:<5} {asn1_type:<34} {rel_str}")
    return 0


def print_contained_decodes(containers: List[Dict[str, Any]], indent: int = 2) -> None:
    pad = " " * indent
    for idx, item in enumerate(containers, start=1):
        field = item.get("field") or item.get("path") or f"container_{idx}"
        msg_type = item.get("message_type") or item.get("interface") or "ASN.1"
        tech = item.get("technology") or ""
        rel = item.get("release") or ""
        print(f"{pad}[Nested #{idx}] {field} -> {msg_type} ({tech} Rel-{rel})")
        decoded = item.get("decoded")
        if isinstance(decoded, str) and decoded.strip():
            for ln in decoded.strip().splitlines():
                print(f"{pad}  {ln}")
        children = item.get("contained_decodes")
        if isinstance(children, list) and children:
            print_contained_decodes(children, indent=indent + 4)


def build_decode_request(
    hex_str: str,
    tech: str,
    protocol: str,
    channel: Optional[str],
    release: str,
    direction: Optional[str],
) -> Dict[str, Any]:
    proto_up = protocol.upper()
    tech_up = tech.upper()
    payload: Dict[str, Any] = {
        "hex": hex_str,
        "technology": tech_up,
        "protocol": proto_up,
    }
    if proto_up == "NAS":
        payload["release"] = "auto"
    elif tech_up == "2G":
        payload["release"] = "auto"
        payload["channel"] = None if not channel or channel.upper() == "AUTO" else channel
    else:
        payload["release"] = "auto" if release.lower() == "auto" else int(release)
        payload["channel"] = None if not channel or channel.upper() == "AUTO" else channel

    if direction and direction.upper() not in {"AUTO", "BOTH"}:
        payload["direction"] = direction.upper()
    else:
        payload["direction"] = None
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="3GPP Rel-19 ASN.1 UPER & NAS CLI parser (client for https://decoder.hicelltek.com)."
    )
    parser.add_argument("payload", nargs="?", help="Hexadecimal PDU, Wireshark hex dump, or Base64 string (use '-' for stdin).")
    parser.add_argument("--tech", default="5G", choices=["2G", "3G", "4G", "5G"], help="3GPP RAT (default: 5G).")
    parser.add_argument("--protocol", default="RRC", choices=["RRC", "NAS"], help="Protocol family (default: RRC).")
    parser.add_argument("--channel", default="AUTO", help="RRC logical channel or ASN.1 root (e.g. DL_DCCH, CG_CONFIG_INFO, RADIO_BEARER_CONFIG, or AUTO).")
    parser.add_argument("--release", default="19", help="3GPP Release integer (12..19) or 'auto' (default: 19).")
    parser.add_argument("--direction", default="AUTO", choices=["AUTO", "DL", "UL"], help="Direction (AUTO, DL, UL).")
    parser.add_argument("--list-channels", action="store_true", help="List all 140 supported 3GPP ASN.1 UPER & NAS interfaces (no API key required).")
    parser.add_argument("--triage", action="store_true", help="Classify wire format (X.509 BER/DER vs NAS TLV vs RRC UPER) and print a 1-click free browser decode URL.")
    parser.add_argument("--batch-csv", help="Decode a multi-frame CSV file (columns: tech,protocol,release,direction,channel,hex) via POST /api/decode/batch.")
    parser.add_argument("--api-key", default=os.environ.get("HICELLTEK_DECODER_API_KEY", ""), help="Pro/Business API key (or set HICELLTEK_DECODER_API_KEY).")
    parser.add_argument("--auto-apply-suggested", action="store_true", help="Automatically retry once when the engine returns suggested_context.")
    parser.add_argument("--json", action="store_true", help="Print raw JSON API response.")
    args = parser.parse_args()

    if args.list_channels:
        tech_arg = args.tech if "--tech" in sys.argv else None
        return cmd_list_channels(tech_arg)

    if args.batch_csv:
        if not args.api_key:
            print(f"Error: --batch-csv requires an API key (--api-key or HICELLTEK_DECODER_API_KEY). Get a 30-day Pro key at: https://hicelltek.com/en/decoder/pricing/", file=sys.stderr)
            return 2
        frames: List[Dict[str, Any]] = []
        with open(args.batch_csv, "r", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            for line_no, row in enumerate(reader, start=1):
                if not row or row[0].strip().startswith("#"):
                    continue
                if len(row) < 6:
                    raise ValueError(f"Line {line_no}: expected 6 CSV columns (tech,protocol,release,direction,channel,hex)")
                t_val, p_val, r_val, d_val, c_val, h_val = [col.strip() for col in row[:6]]
                clean_h, _ = sanitize_hex_payload(h_val)
                r_norm = re.sub(r"^rel[-_]?", "", r_val, flags=re.IGNORECASE) or "auto"
                frames.append(build_decode_request(clean_h, t_val, p_val, c_val or "AUTO", r_norm, d_val or "AUTO"))
        res = http_json("POST", "/api/decode/batch", api_key=args.api_key, body={"frames": frames})
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "ok" else 1

    raw_input = sys.stdin.read() if args.payload == "-" else (args.payload or "")
    if not raw_input.strip():
        parser.print_help()
        return 1

    try:
        clean_hex, detected_fmt = sanitize_hex_payload(raw_input)
    except ValueError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    triage = classify_wire_encoding(clean_hex)
    share_url_en = build_browser_share_url(clean_hex, args.tech, args.protocol, args.channel, args.release, args.direction, "en")

    if args.triage or not args.api_key:
        print(f"Sanitized payload : {len(clean_hex) // 2} bytes (input format: {detected_fmt})")
        print(f"Wire classification: {triage['encoding']}")
        print(f"Engineering note   : {triage['advice']}")
        print(f"\n1-Click Free Browser Decode (3 free/24h, no signup):")
        print(f"  {share_url_en}")
        if not args.api_key and not args.triage:
            print(
                "\nTip: set HICELLTEK_DECODER_API_KEY (Pro EUR 39 / 30d at https://hicelltek.com/en/decoder/pricing/) "
                "to decode directly in your terminal or CI pipeline."
            )
        return 0

    req_body = build_decode_request(clean_hex, args.tech, args.protocol, args.channel, args.release, args.direction)
    res = http_json("POST", "/api/decode", api_key=args.api_key, body=req_body)

    if (
        res.get("status") == "error"
        and isinstance(res.get("suggested_context"), dict)
        and args.auto_apply_suggested
    ):
        sug = res["suggested_context"]
        req_body = build_decode_request(
            clean_hex,
            sug.get("technology") or args.tech,
            sug.get("protocol") or args.protocol,
            sug.get("channel") or "AUTO",
            "auto" if (sug.get("protocol") == "NAS") else args.release,
            sug.get("direction") or "AUTO",
        )
        res = http_json("POST", "/api/decode", api_key=args.api_key, body=req_body)

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "ok" else 1

    if res.get("status") != "ok":
        print(f"Decode status : {res.get('code', 'ERROR')} ({res.get('reason', '')})", file=sys.stderr)
        if res.get("error"):
            print(f"Message       : {res['error']}", file=sys.stderr)
        if res.get("diagnostic"):
            print(f"Diagnostic    : {res['diagnostic']}", file=sys.stderr)
        if isinstance(res.get("suggested_context"), dict):
            print(f"Suggested ctx : {json.dumps(res['suggested_context'])} (re-run with --auto-apply-suggested)", file=sys.stderr)
        return 1

    print(f"OK | {res.get('technology')} {res.get('protocol')} | {res.get('channel') or 'NAS'} | {res.get('message_type')} | Rel-{res.get('release')}")
    decoded_xer = res.get("decoded")
    if isinstance(decoded_xer, str):
        print(decoded_xer.strip())
    elif decoded_xer is not None:
        print(json.dumps(decoded_xer, indent=2, ensure_ascii=False))

    nested = res.get("contained_decodes")
    if isinstance(nested, list) and nested:
        print(f"\nDecoded Nested ASN.1 Containers ({len(nested)}):")
        print_contained_decodes(nested)
    return 0


if __name__ == "__main__":
    sys.exit(main())
