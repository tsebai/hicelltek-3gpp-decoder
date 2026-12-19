# Public examples

The examples in this directory are small, synthetic inputs intended to demonstrate the expected decoder context and input cleaning behaviour. They are not extracted from private HiCellTek repositories, production logs or customer captures.

- **Walk-through guide**: [5g-nr-uper-vs-x509-der.md](5g-nr-uper-vs-x509-der.md) (3 reproducible CLI commands comparing ITU-T X.690 `30 82...` X.509 DER vs 3GPP TS 38.331 `CG-ConfigInfo` ASN.1 UPER).

## 1. 5GMM Registration Reject (raw hex or Wireshark hex dump)

Clean hexadecimal PDU:

```text
7e00441b
```

Pasted directly from a Wireshark hex pane (automatically sanitized by the browser UI to `7e00441b`):

```text
0000   7e 00 44 1b
```

Expected context:

| Field | Value |
| --- | --- |
| Technology | 5G NR / 5GS (`5G`) |
| Protocol | `NAS` |
| Security context | Plain 5GMM message |
| Message | `Registration reject` |
| 5GMM cause | `27` (`N1 mode not allowed`) |

Byte outline:

| Byte | Meaning |
| --- | --- |
| `7e` | 5G mobility management extended protocol discriminator |
| `00` | Plain NAS security header context |
| `44` | Registration Reject message type |
| `1b` | Cause value 27, `N1 mode not allowed` |

Open the [HiCellTek online decoder](https://hicelltek.com/en/decoder/), select `5G` -> `NAS` and paste either form above.

## 2. 5G NR RRC: RRCSetup on DL-CCCH (explicit 3GPP Release)

Hexadecimal PDU:

```text
284000100000
```

Expected context:

| Field | Value |
| --- | --- |
| Technology | `5G` (`NR (5G)`) |
| Protocol | `RRC` |
| Channel | `DL_CCCH` (`DL-CCCH-Message`) |
| 3GPP Release | `Rel-18` (explicit `15`..`19`) |
| Direction | `DL` |
| Message | `RRCSetup` |

## 3. 5G NR EN-DC / Inter-Node: CG-Config with recursive nested containers

Hexadecimal PDU (`3GPP TS 38.331 §11.2.2` `CG-Config`):

```text
18003020A00050050030804944745D30
```

Expected context:

| Field | Value |
| --- | --- |
| Technology | `5G` (`NR (5G)`) |
| Protocol | `RRC` |
| Channel | `CG_CONFIG` (`CG-Config`, alias `SCG_CONFIG`) |
| 3GPP Release | `Rel-18` (explicit `15`..`19`) |
| Direction | `Auto` (`DL` or `UL` also accepted on `BOTH` containers) |
| Nested `contained_decodes` | `scg-CellGroupConfig` (`RRCReconfiguration`) + `scg-RB-Config` (`RadioBearerConfig`) |

## 4. Programmatic REST API call (`Pro` and `Business API`)

Subscribers on the `Pro` (`EUR 39/mo`) and `Business API` (`EUR 129/mo`) plans can call `POST /api/decode` directly from CI pipelines or diagnostic scripts:

```bash
curl -sS -X POST "https://decoder.hicelltek.com/api/decode" \
  -H "Authorization: Bearer $HICELLTEK_DECODER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "hex": "7e00441b",
    "technology": "5G",
    "protocol": "NAS",
    "release": "auto"
  }'
```

Full request/response schemas and batch payload limits (`100` frames / `256 KB` on `Pro`, `500` frames / `1 MB` on `Business API`) are specified in [decoder-public-v1.openapi.json](https://hicelltek.com/openapi/decoder-public-v1.openapi.json).

## Interpretation boundary

A decoded message confirms the fields signalled inside that single PDU. It does not, by itself, identify the full operational root cause. Complete field investigations should correlate Layer 3 signalling with serving/neighbour RF conditions, preceding procedures and core-network evidence (for example in [HiCellTek Analyzer](https://hicelltek.com/en/drive-test-tool-android/)).

Do not publish customer payloads, subscriber identifiers, security material or proprietary captures as examples.
