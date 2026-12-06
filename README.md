# HiCellTek Online 3GPP RRC & NAS Decoder

[Open the HiCellTek 3GPP Decoder](https://hicelltek.com/en/decoder/) · [Pricing & Plans](https://hicelltek.com/en/decoder/pricing/) · [API Docs](https://hicelltek.com/en/api/decoder/) · [OpenAPI 3.1 Contract (`v1.2.0`)](https://hicelltek.com/openapi/decoder-public-v1.openapi.json)

HiCellTek provides an online and REST API decoder for Layer 3 protocol data units (PDUs) from GSM, UMTS, LTE and 5G NR networks. It covers supported RRC and NAS structures from earlier 3GPP releases through Release 19.

The decoding engine is proprietary. This repository contains public documentation, contract references and examples only.

## What the online decoder provides

- GSM, UMTS, LTE and 5G NR workflows across RRC and NAS
- Supported structures through 3GPP Release 19 (`auto` or strict explicit release selection via `/api/capabilities`)
- Automatic browser hex sanitization (strips spaces, line breaks, `0x` prefixes, Wireshark `0000:` byte offsets and timestamps before submission)
- Exact 3GPP diagnostic feedback on rejected frames (`DECODE_FAILED`, `UNSUPPORTED_CHANNEL`, `UNSUPPORTED_RELEASE`, `AMBIGUOUS_DECODE`) with `suggested_context` when a standalone IE/SDU or NAS PDU is submitted under the wrong logical channel
- Tree, raw and table views
- XER export as `.xml` or `.txt`; JSON when supplied by the API
- Expansion of supported LTE containers carrying nested NR configuration (such as EN-DC `nr-SecondaryCellGroupConfig-r15`)
- 3 free successful single-frame RRC and NAS decodes every rolling 24 hours per IP without signup
- Non-renewing `72h Incident Pass` (EUR 15 one-time) for urgent browser troubleshooting, plus `Pro` and `Business API` plans for REST API and batch workflows
- In-memory processing without retention of submitted payload bytes

RRC UPER data is not self-describing. Accurate decoding depends on the radio technology, direction, release family and logical channel supplied with the PDU. When automatic detection is ambiguous, select the exact channel recorded by the capture source.

## Quick start

1. Paste the hexadecimal PDU (raw hex or copied Wireshark hex dump).
2. Select GSM, UMTS, LTE or 5G NR.
3. Select RRC or NAS.
4. Select the logical channel (or standalone IE type) and optional 3GPP release.
5. Decode and inspect the result in Tree, Raw or Table view.

Try it at [hicelltek.com/en/decoder/](https://hicelltek.com/en/decoder/).

## Access model and plans

Only **successful decodes** (`HTTP 200` with `status: "ok"`) decrement quota counters. 3GPP grammar or channel-mismatch rejections (`HTTP 200` with `status: "error"`) and malformed JSON/hex requests (`HTTP 400` / `422`) never consume your free or paid allowance.

| Plan | Price (EUR) | 24h Rolling Cap (`status="ok"`) | Period Ceiling (`status="ok"`) | Batch (`/api/decode/batch`) | API Keys & Rate | Scope |
| --- | --- | --- | --- | --- | --- | --- |
| **Free** | EUR 0 | 3 / IP | 3 per rolling 24h | Not included | None (Turnstile required) | Interactive browser single-frame |
| **72h Incident Pass** | EUR 15 one-time | 50 frames | 100 max over 72h | Not included | None (`1 req/s`) | Non-renewing 72h browser single-frame |
| **Pro** | EUR 39/mo or EUR 390/yr | 500 frames | 5,000 / 30d | Up to 100 frames (256 KB) | 1 private key (`3 req/s`) | Web, REST API & batch |
| **Business API** | EUR 129/mo or EUR 1,290/yr | 2,500 frames | 25,000 / 30d | Up to 500 frames (1 MB) | Up to 3 private keys (`10 req/s`) | Web, REST API & batch |
| **Enterprise, OEM / L3 SDK & HiCellTek Analyzer** | Custom quote | Uncapped local (OEM/SDK) · Dedicated Cloud | Unmetered local (OEM/SDK) · Dedicated Cloud | Local L3 SDK or HiCellTek Analyzer | Embedded SDK / Dedicated API + SLA | OEM / on-premise L3 SDK (never metered by frame count), > 25,000/30d Cloud API, or `.hlog` / `.pcap` in HiCellTek Analyzer |

The Free tier and the `72h Incident Pass` are strictly limited to interactive single-frame browser use; they are not API licences and must not be scripted or used to bypass paid API controls. Full drive-test campaign post-processing (`.hlog`, `.pcap`, synchronized RF + L3 + VoLTE KPIs) is handled by [HiCellTek Analyzer](https://hicelltek.com/en/pricing/).

## Programmatic REST API (`Pro` & `Business API`)

Machine-readable endpoints and schemas are published in [decoder-public-v1.openapi.json](https://hicelltek.com/openapi/decoder-public-v1.openapi.json):

- `GET https://decoder.hicelltek.com/api/capabilities`: supported technologies, protocols, logical channels and 3GPP release matrix
- `GET https://decoder.hicelltek.com/api/access-policy`: active server-side quota and batch policy (`decoder-access-policy.v2`)
- `POST https://decoder.hicelltek.com/api/decode`: authenticated single-frame RRC/NAS decoding (`Authorization: Bearer <API_KEY>`)
- `POST https://decoder.hicelltek.com/api/decode/batch`: authenticated multi-frame batch decoding (`100` frames / `256 KB` on Pro, `500` frames / `1 MB` on Business API)

## Minimal 5G NAS example

```text
7e00441b
```

In the expected plain 5GMM context, the bytes represent:

- `7e`: 5G mobility management extended protocol discriminator
- `00`: plain NAS security header context
- `44`: Registration Reject message type
- `1b`: 5GMM cause 27, `N1 mode not allowed`

A decoded reject cause identifies what the network signalled. One message alone is not enough to establish a complete root cause. Correlate it with the registration procedure, radio conditions, preceding NAS exchanges and network-side evidence.

More examples and API usage notes are available in [examples/README.md](examples/README.md).

## HiCellTek Decoder, HiCellTek Analyzer or Wireshark?

- Use **HiCellTek Online Decoder** when you need instant browser or CI/API inspection of isolated RRC/NAS hex PDUs or bounded batches without setting up local DLT/dissector tables.
- Use **[Wireshark](https://www.wireshark.org/docs/wsug_html_chunked/ChIOOpenSection)** when inspecting general multi-protocol packet captures (`.pcap` / `.pcapng`) on a workstation.
- Use **[HiCellTek Analyzer](https://hicelltek.com/en/drive-test-tool-android/)** when post-processing complete field measurement campaigns with RF KPIs, Layer 3 RRC/NAS timelines and VoLTE QoE correlation.

## Supported protocol references

The public compatibility scope is documented in [docs/supported-protocols.md](docs/supported-protocols.md). Relevant official specifications include:

- [3GPP TS 38.331: NR Radio Resource Control](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=3197)
- [3GPP TS 36.331: E-UTRA Radio Resource Control](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=2440)
- [3GPP TS 25.331: Radio Resource Control (UMTS)](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1180)
- [3GPP TS 44.018: Mobile radio interface layer 3 specification; Radio Resource Control (GSM)](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=2779)
- [3GPP TS 24.501: 5GS NAS](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=3370)
- [3GPP TS 24.301: EPS NAS](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1072)
- [3GPP TS 24.008: Core network protocols; Stage 3 (2G/3G NAS)](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1076)

## Validation boundary

A bounded validation corpus contains 63,375 cases:

- 36,904 expected decodes
- 26,471 expected safe rejections
- Zero oracle or transport failures within that bounded scope

These results describe the cited corpus. They do not guarantee universal decoding of every frame, optional extension, vendor-specific structure, malformed input or message lacking its required channel and release context. See [docs/privacy-and-validation.md](docs/privacy-and-validation.md).

## Related resources

- [HiCellTek Online 3GPP Decoder](https://hicelltek.com/en/decoder/)
- [HiCellTek Decoder Pricing & Plans](https://hicelltek.com/en/decoder/pricing/)
- [HiCellTek Decoder REST API](https://hicelltek.com/en/api/decoder/)
- [How to decode 5G NR RRC messages online](https://dev.to/hicelltek/how-to-decode-5g-nr-rrc-messages-online-2oo9)
- [TelecomHall: 3GPP Messages Decoder discussion](https://www.telecomhall.net/t/3gpp-messages-decoder/12258/15)

## Repository scope

This repository does not contain the decoding engine, ASN.1 implementation, production configuration, binaries, API credentials, private captures or validation corpus. It is not an open-source release of the HiCellTek decoder.
