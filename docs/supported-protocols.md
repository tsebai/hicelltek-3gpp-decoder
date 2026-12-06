# Supported protocol scope

HiCellTek provides browser-based and REST API decoding for supported RRC and NAS structures across four mobile-network generations. The current public scope extends from earlier 3GPP releases through Release 19.

## Compatibility overview

| Generation | RRC scope | NAS scope | Primary public reference |
| --- | --- | --- | --- |
| GSM / GERAN | Supported RR structures (including `L2 Pseudo-Length` handling on `BCCH` / `CCCH` / `PCH` / `AGCH`) | MM, GMM and SM supported structures | TS 44.018 and TS 24.008 |
| UMTS / UTRA | Supported structures (`auto` and strict Releases 12 to 19) | MM, GMM and SM supported structures | TS 25.331 and TS 24.008 |
| LTE / E-UTRA | Supported structures (`auto` and strict Releases 12 to 19, including NB-IoT channels) | EPS EMM and ESM supported structures | TS 36.331 and TS 24.301 |
| 5G NR / NG-RAN | Supported OTA channels and standalone IE types (`auto` and strict Releases 15 to 19) | 5GMM and 5GSM supported structures | TS 38.331 and TS 24.501 |

Live machine-readable channel and release matrices can be queried via `GET https://decoder.hicelltek.com/api/capabilities`.

## Official specifications

- [3GPP TS 38.331: NR Radio Resource Control](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=3197)
- [3GPP TS 36.331: E-UTRA Radio Resource Control](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=2440)
- [3GPP TS 25.331: Radio Resource Control (UMTS)](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1180)
- [3GPP TS 44.018: Mobile radio interface layer 3 specification; Radio Resource Control (GSM)](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=2779)
- [3GPP TS 24.501: NAS protocol for 5GS](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=3370)
- [3GPP TS 24.301: NAS protocol for EPS](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1072)
- [3GPP TS 24.008: Core network protocols; Stage 3](https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=1076)

## Required decoding context (PDU vs standalone SDU/IE)

RRC payloads encoded with UPER are not self-describing. A valid decoding request includes:

1. The hexadecimal Layer 3 PDU without outer capture-file or baseband transport headers (PCAP, PCAPNG, GSMTAP v2 or diagnostic headers must be stripped before submission).
2. The radio technology (`2G`, `3G`, `4G`, `5G`).
3. Protocol selection (`RRC` or `NAS`).
4. The exact logical channel (for example `DL_DCCH`, `UL_DCCH`, `BCCH_DL_SCH`, `BCCH_BCH`) **or** the standalone ASN.1 IE type (such as `RRCRECONFIGURATION` or `UE_MRDC_CAPABILITY`) when decoding an un-enveloped IE rather than a logical-channel PDU.
5. Optional explicit 3GPP release (`12`..`19`) when strict schema validation against a single release is required instead of `auto`.

When a frame fails 3GPP validation because of a channel/direction mismatch, standalone IE vs channel-PDU confusion, release extension mismatch or unstripped capture header, the service returns structured diagnostic fields (`error`, `reason`, `diagnostic`, `reference`, `suggested_context`) so the engineer can switch directly to the matching grammar without consuming quota.

## Nested LTE to NR structures

For supported EN-DC messages, HiCellTek detects and expands NR configuration containers nested inside LTE RRC messages, such as an LTE `RRCConnectionReconfiguration` carrying an NR `CellGroupConfig` (`nr-SecondaryCellGroupConfig-r15`).

## Boundaries

- Ciphered NAS payloads (`security header type` indicating ciphered NAS without plain inner message) cannot be interpreted in plaintext without deciphering keys and are rejected explicitly rather than misreported as valid messages.
- Outer capture headers (PCAP, PCAPNG, GSMTAP, diagnostic wrappers) are not part of the 3GPP Layer 3 PDU and are flagged for removal.
- Malformed, truncated, trailing-garbage, metadata-incoherent or unsupported frames are rejected deliberately (`status: "error"`).
- Support through Release 19 does not imply that every optional extension or vendor-specific structure is implemented.

The proprietary engine is not distributed through this repository.
