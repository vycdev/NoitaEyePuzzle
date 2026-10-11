# Reproduce the metadata-header screen

Status: completed Tier1 body-only trial; no coherent text in all72 inspected bodies.

Use a separate reproduction checkout to preserve the committed historical
receipts. Dependencies are Python3 standard library, the two source-pinned
project helpers named in INPUTS, `data/derived/messages.json`, and the public
original keyword packet at
`results/tier1_keyword_autokey_20261010/generated/KEYS.json` (765,762 bytes,
SHA-256 `40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835`).
Its source/preparation recipe is in the original keyword INPUTS receipt;
`--prepare` regenerates that packet without an Eye trial. Do not run its
historical `--run` experiment to prepare this screen. No seed, source fetch
or private fixture is needed for this eight-key application.

Run from the reproduction repository:

```text
python scripts/tier1_lc4_metadata_header.py --root . --run
```

This performs the pinned-helper and known-key preflight before opening the
Eye messages, then writes all72 bodies and an exact execution snapshot into
ignored `generated/`. Read every complete body in `TRANSCRIPTS.json` without
dropping numbers, punctuation or invalid positions. Headers are literal
metadata and cannot be claimed as decoded plaintext.

Record the inspection in `generated/INSPECTION.json`: date/reader, raw
SHA-256 of that transcript file, `bodies_read`, `coherent_passages`, inspection
method and limits. The historical receipt and its SHA are preserved in
RESULT. Only after reading all72 bodies and finding0 coherent passages:

```text
python scripts/tier1_lc4_metadata_header.py --root . --finalize-inspection
```

A coherent passage requires immediate SIGNAL reporting and Tier2 follow-up;
do not record a NOTHING receipt in that case. Ordinary body re-encryption
and verbatim-header framing checks are implementation checks, not evidence
that the supplied key is correct. The finalizer records human inspection;
it cannot automate that judgment or establish a full-message decode.
