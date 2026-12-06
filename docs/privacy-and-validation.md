# Privacy, HTTP diagnostics and validation

## Processing model

Submitted hexadecimal frames are processed in memory and raw payload bytes are not retained by the online decoder. The public workflow is designed for isolated Layer 3 protocol data units and bounded API batches, not for uploading private capture archives.

Users remain responsible for removing subscriber identifiers (such as IMSI, SUCI/SUPI, GUTI or IMEI/PEI), security keys and other sensitive information before sharing a decoded output outside their authorized environment.

This repository intentionally contains no:

- Customer or production payloads
- Private validation corpus
- API keys, credentials or secrets
- Server or deployment configuration
- Proprietary source code or binaries

## HTTP response and quota semantics

As documented in [decoder-public-v1.openapi.json](https://hicelltek.com/openapi/decoder-public-v1.openapi.json) (`v1.2.0`):

- **`HTTP 200` with `status: "ok"`**: frame decoded under the selected 3GPP grammar. Counts as `1` decoded frame toward the active tier's rolling 24h / period quota.
- **`HTTP 200` with `status: "error"`**: syntactically valid hex request processed by the decoder but rejected by 3GPP rules (`DECODE_FAILED`, `UNSUPPORTED_RELEASE`, `UNSUPPORTED_CHANNEL`, `AMBIGUOUS_DECODE`), returning exact `reason`, `diagnostic`, `reference` and optional `suggested_context`. **Does not decrement quota.**
- **`HTTP 422`**: reserved strictly for malformed JSON schema or invalid non-hexadecimal input. **Does not decrement quota.**
- **`HTTP 429`**: returned when a tier's rolling 24h or period decode allowance (`FREE_INTERACTIVE_QUOTA_EXCEEDED`, `PAID_DAILY_QUOTA_EXCEEDED`, `PAID_PERIOD_QUOTA_EXCEEDED`) or per-second rate limit is reached.

## Bounded validation result

The published bounded validation scope contains 63,375 cases:

| Expected outcome | Cases |
| --- | ---: |
| Successful decode | 36,904 |
| Safe rejection | 26,471 |
| Total | 63,375 |

Within this bounded scope, the recorded result is zero oracle failures and zero transport failures. Also audited across the 717 multi-release capability combinations (`auto` and explicit Releases 12 to 19 across 2G RR, 3G RRC, 4G RRC, 5G NR RRC and multi-RAT NAS) and negative boundary vectors so unknown NAS message types or GSM `L2 Pseudo-Length` headers are never silently accepted as false positives.

## What the result establishes

The result establishes the expected behaviour on the cited bounded corpus: valid in-scope inputs decode deterministically, while designated malformed, ciphered or context-mismatched inputs are rejected safely with explicit diagnostics.

## What the result does not establish

It is not a claim that every possible RRC or NAS bit sequence will decode. Results outside the corpus still depend on:

- Correct radio technology and logical-channel metadata
- The appropriate 3GPP release grammar
- Whether the message is ciphered
- Optional or vendor-specific extensions
- Truncation, non-zero proprietary padding and capture framing

A decoder output should be treated as one item of technical evidence. Root-cause analysis requires correlation with the surrounding signalling procedure, radio measurements and core-network context.

## Proprietary-engine notice

The decoding engine is proprietary. This repository contains public documentation and examples only. No licence to the engine, its source code, generated ASN.1 artefacts or binaries is granted by this repository.
