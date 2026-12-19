# 5G NR ASN.1 UPER vs X.509 BER/DER: 3 Reproducible CLI Commands

Engineers searching for an **ASN.1 decoder online** or **Python ASN.1 UPER parser** frequently run into a classic wire-encoding mismatch:

- **ITU-T X.690 BER / DER** (X.509 TLS certificates, PKCS, LDAP, SNMP) is **byte-aligned Tag-Length-Value (TLV)** and almost always starts with `30 82 ...` (`SEQUENCE` tag `0x30` + multi-byte length).
- **ITU-T X.691 Unaligned PER (UPER)** used by **3GPP TS 38.331 (5G NR RRC)**, **TS 36.331 (4G LTE / NB-IoT / C-V2X RRC)** and **TS 25.331 (3G UMTS RRC)** strips **all tags and outer lengths** to save radio spectrum. Without the exact 3GPP logical channel or ASN.1 root type and Release (`Rel-12` to `Rel-19`), generic BER/DER parsers fail immediately with `unknown tag` or `invalid length`.
- **3GPP NAS** (`TS 24.501` 5GS / `TS 24.301` EPS) is **not ASN.1 at all**: it uses byte-aligned 3GPP TLV starting with `7E ...` (5GS) or `07 ...` / `[1-4]7 ...` (EPS).

Below are **3 reproducible terminal commands** using [`asn1-uper-3gpp-cli.py`](../asn1-uper-3gpp-cli.py) (or `pip install hicelltek-3gpp-decoder`) that require zero external Python dependencies and connect directly to the [HiCellTek Online ASN.1 UPER Parser](https://hicelltek.com/en/asn1-decoder/) ([French version](https://hicelltek.com/decodeur-asn1-uper/)).

---

## Command 1: List all 58 pre-compiled 5G NR `TS 38.331` ASN.1 UPER roots (no API key required)

```bash
python asn1-uper-3gpp-cli.py --list-channels --tech 5G
# Or after `pip install hicelltek-3gpp-decoder`:
hicelltek-3gpp-decoder --list-channels --tech 5G
```

What this verifies:
- Queries `GET https://decoder.hicelltek.com/api/capabilities` (`140` verified capabilities across 2G, 3G, 4G LTE and 5G NR).
- Prints all `58` 5G NR RRC ASN.1 UPER entry points (`BCCH_BCH`, `DL_CCCH`, `DL_DCCH`, `UL_DCCH`, 19 standalone PDU roots such as `RRCSETUP` and `RRCRECONFIGURATION`, plus all 8 inter-node / EN-DC root messages from `3GPP TS 38.331 §11.2.2` such as `CG_CONFIG`, `CG_CONFIG_INFO`, `HANDOVER_COMMAND` and `CG_CANDIDATE_LIST_R17`) along with their supported 3GPP Release span (`Rel-15..Rel-19`).

---

## Command 2: Instant wire triage (`30 82...` X.509 DER vs `TS 38.331` `CG-ConfigInfo` UPER) + 1-click `#share=` browser URL

 First, run `--triage` on an X.509 DER header (`30 82...`) to see how BER/DER is caught before hitting an UPER grammar:

```bash
python asn1-uper-3gpp-cli.py --triage \
  30820122300D06092A864886F70D01010105000382010F003082010A0282010100C4F3A9E1B27D44112233445566778899AABBCCDDEEFF0011
```

Output:
- Detects `ITU-T X.690 ASN.1 BER/DER (likely X.509 / PKCS / CMS)` (`Starts with 30 82...`) and directs X.509 payloads to `openssl asn1parse` instead of wasting a 3GPP UPER decode.

Next, run `--triage` on a real synthetic **5G NR `TS 38.331 §11.2.2` `CG-ConfigInfo`** UPER container (22 bytes, no `0x30` tag):

```bash
python asn1-uper-3gpp-cli.py --triage --tech 5G --channel CG_CONFIG_INFO --release 19 \
  10080C101400000000000000000000061009288E8BA6
```

Output:
- Classifies the 22-byte buffer as a candidate **3GPP ASN.1 UPER bitstream**.
- Prints a **client-only `#share=` permalink** that opens [https://hicelltek.com/en/asn1-decoder/](https://hicelltek.com/en/asn1-decoder/) with `5G`, `RRC`, `CG_CONFIG_INFO`, `Rel-19` and the hex buffer pre-filled in your browser (`3 free decodes / 24h`, zero signup, zero `.asn1` schema upload).

---

## Command 3: Recursive terminal / CI decode of nested `OCTET STRING` containers (`Pro` / `Business API`)

In EN-DC and X2/Xn/N2 handovers, outer ASN.1 messages embed inner UPER bitstreams inside `OCTET STRING` fields (`CG-ConfigInfo` -> `ue-CapabilityInfo` (`UE-CapabilityRAT-ContainerList`) -> `UE-NR-Capability`, plus `scg-RB-Config` (`RadioBearerConfig`)).

With a [30-Day Prepaid Pro key (EUR 39, no auto-renewal)](https://hicelltek.com/en/decoder/pricing/):

```bash
export HICELLTEK_DECODER_API_KEY="<YOUR_PRO_KEY>"
python asn1-uper-3gpp-cli.py --tech 5G --channel CG_CONFIG_INFO --release 19 \
  10080C101400000000000000000000061009288E8BA6
```

Output:
- Decodes the outer `CG-ConfigInfo` XER XML tree (`status: "ok"`).
- Automatically expands and prints all nested `contained_decodes` (`UE-CapabilityRAT-ContainerList` -> `UE-NR-Capability` and `RadioBearerConfig`) in one pass without manual byte slicing.

---

## Further reading & interactive tools

- **Interactive 3GPP Rel-19 ASN.1 UPER Parser (EN)**: [https://hicelltek.com/en/asn1-decoder/](https://hicelltek.com/en/asn1-decoder/)
- **Décodeur ASN.1 en ligne & Parseur UPER 3GPP Rel-19 (FR)**: [https://hicelltek.com/decodeur-asn1-uper/](https://hicelltek.com/decodeur-asn1-uper/)
- **Engineering deep dive (UPER vs BER/DER wire layout)**: [Why Generic BER/DER ASN.1 Parsers Fail on 3GPP Hex](https://hicelltek.com/en/blog/asn1-uper-vs-ber-der-parser-decode-3gpp-hex-online/)
- **Prepaid Pro & Business REST API keys**: [https://hicelltek.com/en/decoder/pricing/](https://hicelltek.com/en/decoder/pricing/)
