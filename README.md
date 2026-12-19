# HiCellTek Online 3GPP RRC, NAS & ASN.1 UPER Decoder

**[English](README.md)** · **[简体中文 (Chinese)](README.zh-CN.md)** · [Online ASN.1 Decoder & UPER Parser](https://hicelltek.com/en/asn1-decoder/) · [Décodeur ASN.1 & Parseur UPER (FR)](https://hicelltek.com/decodeur-asn1-uper/) · [3GPP RRC/NAS Hub](https://hicelltek.com/en/decoder/) · [中文在线解码器](https://hicelltek.com/zh/decoder/) · [Compatibility Matrix (140 Capabilities)](https://hicelltek.com/en/decoder/validation/) · [Pricing & Plans](https://hicelltek.com/en/decoder/pricing/) · [OpenAPI 3.1 Contract (`v1.2.0`)](https://hicelltek.com/openapi/decoder-public-v1.openapi.json)

HiCellTek provides an online and REST API decoder for Layer 3 protocol data units (PDUs) from GSM, UMTS, LTE and 5G NR networks. It covers **140 verified 3GPP capabilities** (`136` RRC/RR interfaces + `4` NAS families) from earlier 3GPP releases through Release 19 inclusive.

The decoding engine is proprietary. This repository contains public documentation, contract references and examples only.

## What the online decoder provides

- **140 runtime-published 3GPP capabilities** (`GET https://decoder.hicelltek.com/api/capabilities`): `136` RRC/RR interfaces (`2G`: 7, `3G`: 32, `4G`: 39 including LTE-M, NB-IoT FDD/TDD, SC-PTM, eMBMS, Sidelink ProSe & C-V2X, `5G`: 58 including 19 standalone RRC PDU roots and all 8 `3GPP TS 38.331 §11.2.2` inter-node / EN-DC root messages) + `4` NAS families (`2G`, `3G`, `4G`, `5G`)
- Supported structures through 3GPP Release 19 (explicit 3GPP Release selection in the web UI for `3G`/`4G`/`5G` UPER RRC, `auto` on `NAS` and `2G` GSM RR; `auto` or explicit release via REST API)
- Flexible channel resolution accepting canonical names (`DL_DCCH`, `CG_CONFIG`, `SBCCH_SL_BCH_V2X_R14`), `Auto` unconstrained channel detection (`channel: null`), hyphenated/EN-DC aliases (`DL-DCCH`, `SCG_CONFIG`, `SCG_CONFIG_INFO`) and ASN.1 root types (`RRCSetup`, `CG-Config`, `CG-ConfigInfo`, `HandoverPreparationInformation`)
- Automatic browser hex sanitization (strips spaces, line breaks, `0x` prefixes, Wireshark `0000:` byte offsets, timestamps and Base64 wrappers before submission)
- Clear 3GPP diagnostic feedback on rejected frames with 1-click interface switching in the web UI when a standalone IE/SDU, inter-node container or NAS PDU is submitted under a mismatched logical channel
- Tree, raw and table views
- XER export as `.xml` or `.txt`; JSON when supplied by the API
- Automatic multi-level expansion of nested ASN.1 containers across LTE and 5G NR (including `CG-Config`, `CG-ConfigInfo`, `HandoverCommand`, `HandoverPreparationInformation`, `UERadioAccessCapabilityInformation` -> `UE-NR-Capability` / `UE-MRDC-Capability` / `UE-EUTRA-Capability`, and LTE EN-DC `nr-SecondaryCellGroupConfig-r15`)
- 3 free successful single-frame RRC and NAS decodes every rolling 24 hours per IP without signup
- Non-renewing `72h Incident Pass` (EUR 15 one-time) for urgent browser troubleshooting, plus `Pro` and `Business API` plans for REST API and batch workflows
- In-memory processing without retention of submitted payload bytes

RRC UPER data is not self-describing. Accurate decoding depends on the radio technology, direction, release family and logical channel supplied with the PDU. When automatic detection is ambiguous, select the exact channel recorded by the capture source.

## Quick start

1. Paste the hexadecimal PDU (raw hex or copied Wireshark hex dump).
2. Select GSM, UMTS, LTE or 5G NR.
3. Select RRC or NAS.
4. For RRC, select the logical channel (or standalone ASN.1 root entry point) and the 3GPP Release matching the capture (`Rel-12`..`Rel-19` on UMTS/LTE, `Rel-15`..`Rel-19` on 5G NR; `NAS` and `2G` GSM RR use `Auto`).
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

### Zero-dependency Python ASN.1 UPER & 3GPP CLI (`pip install hicelltek-3gpp-decoder`)

Install from PyPI (or run [`asn1-uper-3gpp-cli.py`](asn1-uper-3gpp-cli.py) directly from this repository) for a pure-stdlib Python 3 CLI that lists all 140 pre-compiled 3GPP ASN.1 UPER / NAS interfaces, triages hex buffers (separating ITU-T X.690 `30 82...` X.509 BER/DER certificates from 3GPP NAS TLV and RRC UPER bitstreams), generates 1-click `#share=` browser permalinks, and runs single-frame or 100-frame CSV batch decodes in CI:

```bash
pip install hicelltek-3gpp-decoder

# 1. List all 58 pre-compiled 5G NR TS 38.331 ASN.1 UPER roots (no API key required)
hicelltek-3gpp-decoder --list-channels --tech 5G

# 2. Classify a hex payload & generate a 1-click free browser URL on hicelltek.com/en/asn1-decoder/
hicelltek-3gpp-decoder --triage --tech 5G --channel CG_CONFIG_INFO \
  10080C101400000000000000000000061009288E8BA6

# 3. Authenticated terminal / CI decode with recursive nested OCTET STRING expansion
export HICELLTEK_DECODER_API_KEY="<YOUR_PRO_KEY>"
hicelltek-3gpp-decoder --tech 5G --channel CG_CONFIG_INFO --release 19 \
  10080C101400000000000000000000061009288E8BA6
```

See the step-by-step reproducible walk-through in [examples/5g-nr-uper-vs-x509-der.md](examples/5g-nr-uper-vs-x509-der.md), and read our wire-level breakdown on why X.509 BER/DER parsers fail on cellular radio frames: [Why Generic BER/DER ASN.1 Parsers Fail on 3GPP Hex (And How to Parse ASN.1 UPER Online)](https://hicelltek.com/en/blog/asn1-uper-vs-ber-der-parser-decode-3gpp-hex-online/).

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

- [HiCellTek Online ASN.1 Decoder & ASN.1 UPER Parser](https://hicelltek.com/en/asn1-decoder/)
- [Décodeur ASN.1 en ligne & Parseur ASN.1 UPER (FR)](https://hicelltek.com/decodeur-asn1-uper/)
- [Why Generic BER/DER ASN.1 Parsers Fail on 3GPP Hex](https://hicelltek.com/en/blog/asn1-uper-vs-ber-der-parser-decode-3gpp-hex-online/)
- [HiCellTek Online 3GPP Decoder](https://hicelltek.com/en/decoder/)
- [HiCellTek Decoder Pricing & Plans](https://hicelltek.com/en/decoder/pricing/)
- [HiCellTek Decoder REST API](https://hicelltek.com/en/api/decoder/)
- [How to decode 5G NR RRC messages online](https://dev.to/hicelltek/how-to-decode-5g-nr-rrc-messages-online-2oo9)
- [TelecomHall: 3GPP Messages Decoder discussion](https://www.telecomhall.net/t/3gpp-messages-decoder/12258/15)

## Repository scope

This repository does not contain the decoding engine, ASN.1 implementation, production configuration, binaries, API credentials, private captures or validation corpus. It is not an open-source release of the HiCellTek decoder.

---
<!-- TAKWA_ECOSYSTEM_BACKLINKS_V2 -->
## Complete 3GPP, Wireshark & Multi-Vendor RAN Engineering Ecosystem

- **Online 3GPP Decoders & Telecom APIs ([hicelltek.com](https://hicelltek.com/en/))**:
  - [Free Online 3GPP Rel-19 RRC & NAS Decoder](https://hicelltek.com/en/decoder/) · [UE Capability Decoder](https://hicelltek.com/en/ue-capability-decoder/) · [TAC & 2G/3G Sunset Readiness Lookup](https://hicelltek.com/en/tac-lookup/) · [Spectrum Allocations Lookup](https://hicelltek.com/en/spectrum-lookup/) · [5G NR PRB Interference Visualizer](https://hicelltek.com/tools/nr-prb-interference-visualizer/)
- **Mobile 2G-5G Field Diagnostics**:
  - [HiCellTek: 5G Signal & Layer 3 on Google Play](https://play.google.com/store/apps/details?id=com.hicelltek.monitor) (Universal Non-Root Mode + Multi-Chipset Expert Root Mode) · [HiCellTek Pro Field, 6-UE Bluetooth 3x2 Controller & HiCellTek Analyzer](https://hicelltek.com/en/pricing/)
- **10 Free Browser 3GPP Simulators & 29 Multi-Vendor RAN Audit Toolkits ([takwasebai.com](https://takwasebai.com/en/))**:
  - [5G Massive MIMO 64T64R & 65ms MAC BFR Calculator](https://takwasebai.com/en/calculators/5g-massive-mimo-beamforming-csi-rs-bfr-calculator/) · [Ericsson / Nokia / Huawei Event A3 Scaling Converter](https://takwasebai.com/en/ericsson-nokia-huawei-event-a3-offset-scaling/) · [All-Access 3GPP & Multi-Vendor RAN Engineering Library](https://takwasebai.com/en/pricing/) · [France 5G NR & 2G Sunset ANFR Observatory](https://github.com/tsebai/france-5g-anfr-observatory)
