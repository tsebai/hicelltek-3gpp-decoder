# Supported protocol scope

HiCellTek provides browser-based and REST API decoding for supported RRC and NAS structures across four mobile-network generations. The active runtime catalog (`GET https://decoder.hicelltek.com/api/capabilities`) publishes **140 verified 3GPP capabilities** (`136` RRC/RR interfaces + `4` NAS protocol families) extending from earlier 3GPP releases through Release 19 inclusive.

## Compatibility overview (140 capabilities)

| Generation | RRC / RR interfaces | NAS families | RRC scope | NAS scope | Primary public reference |
| --- | ---: | ---: | --- | --- | --- |
| GSM / GERAN (`2G`) | `7` | `1` | GSM RR logical channels (`BCCH`, `CCCH`, `SDCCH`, `FACCH`, `SACCH`, `AGCH`, `PCH`, including `L2 Pseudo-Length` handling) | MM, CC, SMS, SS, GMM and SM (`Auto`) | TS 44.018 and TS 24.008 |
| UMTS / UTRA (`3G`) | `32` | `1` | `10` OTA logical channels, `21` MIB/SIB1..SIB19/SB blocks and `INTERRAT_HANDOVER_INFO` (Releases 12 to 19) | MM, CC, SMS, SS, GMM and SM (`Auto`) | TS 25.331 and TS 24.008 |
| LTE / E-UTRA (`4G`) | `39` | `1` | `9` OTA logical channels, `3` inter-node handover, `2` EN-DC/SCG, `2` UE capabilities, `1` LTE-M (`BCCH_DL_SCH_BR`), `13` NB-IoT FDD, `2` NB-IoT TDD (`BCCH_BCH_TDD_NB`, `TDD_UE_CAPABILITY_NB_R15`), `1` SC-PTM (`SC_MCCH_R13`), `2` eMBMS (`BCCH_BCH_MBMS`, `BCCH_DL_SCH_MBMS`), `2` Sidelink ProSe and `2` C-V2X (`SBCCH_SL_BCH_V2X_R14`, `SL_V2X_PRECONFIGURATION_R14`) (Releases 12 to 19) | EPS EMM and ESM (`Auto`) | TS 36.331 and TS 24.301 |
| 5G NR / NG-RAN (`5G`) | `58` | `1` | `9` NR OTA logical channels, `13` MIB/SIB1..SIB21 entry points, `19` standalone RRC message roots (`RRCSETUP`..`MEASRESULTSCG_FAILURE`), `8` `TS 38.331 §11.2.2` inter-node & EN-DC root messages (`HANDOVER_COMMAND`, `HANDOVER_PREPARATION_INFORMATION`, `MEASUREMENT_TIMING_CONFIGURATION`, `CG_CONFIG`, `CG_CONFIG_INFO`, `CG_CANDIDATE_LIST_R17`, `UE_RADIO_ACCESS_CAPABILITY_INFORMATION`, `UE_RADIO_PAGING_INFORMATION`), `2` configuration containers (`CELLGROUPCONFIG`, `RADIOBEARERCONFIG`) and `7` UE capability containers (Releases 15 to 19) | 5GMM and 5GSM (`Auto`) | TS 38.331 and TS 24.501 |

Live machine-readable channel and release matrices can be queried via `GET https://decoder.hicelltek.com/api/capabilities` and browsed at [hicelltek.com/en/decoder/validation/](https://hicelltek.com/en/decoder/validation/).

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
4. For `RRC`, the logical channel (for example `DL_DCCH`, `UL_DCCH`, `BCCH_DL_SCH`, `BCCH_BCH`), `Auto` (`channel: null`) for unconstrained detection, **or** the standalone / inter-node ASN.1 root entry point (such as `RRCSETUP`, `RRCRECONFIGURATION`, `CG_CONFIG`, `CG_CONFIG_INFO`, `HANDOVER_PREPARATION_INFORMATION`, `SBCCH_SL_BCH_V2X_R14` or `UE_MRDC_CAPABILITY`). Canonical names, hyphenated/EN-DC aliases (`DL-DCCH`, `SCG_CONFIG`, `CG-CandidateList`) and ASN.1 root types (`RRCSetup`, `CG-Config`, `SBCCH-SL-BCH-Message-V2X-r14`) are accepted. For `NAS`, `channel` must be omitted or `null`.
5. For `3G`, `4G` and `5G` `RRC`, the explicit 3GPP Release (`12`..`19` or `15`..`19`) in the interactive browser UI (or explicit integer / `"auto"` via REST API). For `NAS` and `2G` GSM RR, `release` must always be `"auto"`.

When a frame fails 3GPP validation because of a channel/direction mismatch, standalone IE vs channel-PDU confusion, release extension mismatch or unstripped capture header, the service returns structured diagnostic fields (`error`, `reason`, `diagnostic`, `reference`, `suggested_context`) so the engineer can switch directly to the matching grammar without consuming quota.

## Nested inter-node, EN-DC and UE capability containers (`contained_decodes`)

For supported inter-node and dual-connectivity messages (`3GPP TS 36.331` and `3GPP TS 38.331 §11.2.2`), HiCellTek automatically decodes nested ASN.1 UPER octet-string containers recursively and returns them in `contained_decodes` (for example `CG-Config` -> `RRCReconfiguration` + `RadioBearerConfig`, `CG-ConfigInfo` or `UERadioAccessCapabilityInformation` -> `UE-CapabilityRAT-ContainerList` -> `UE-NR-Capability` / `UE-MRDC-Capability` / `UE-EUTRA-Capability`, and LTE `RRCConnectionReconfiguration` carrying `nr-SecondaryCellGroupConfig-r15`).

## Boundaries

- Ciphered NAS payloads (`security header type` indicating ciphered NAS without plain inner message) cannot be interpreted in plaintext without deciphering keys and are rejected explicitly rather than misreported as valid messages.
- Outer capture headers (PCAP, PCAPNG, GSMTAP, diagnostic wrappers) are not part of the 3GPP Layer 3 PDU and are flagged for removal.
- Malformed, truncated, trailing-garbage, metadata-incoherent or unsupported frames are rejected deliberately (`status: "error"`).
- Support through Release 19 does not imply that every optional extension or vendor-specific structure is implemented.

The proprietary engine is not distributed through this repository.
