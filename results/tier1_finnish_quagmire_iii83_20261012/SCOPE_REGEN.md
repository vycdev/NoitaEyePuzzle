# Exact fresh regeneration

Python3 standard library only; no seeds. Run from the repository root after importing the own source. Use a fresh output directory. The original package's generated/inputs mirror preserves exact preparation/context/source packet/old metadata bytes and the canonical bytes copied during the one original access. These are exact allowlisted snapshots, not an exported repository or private/truth corpus.

    python scripts/tier1_finnish_quagmire_iii83.py --root . --input-root results/tier1_finnish_quagmire_iii83_20261012/generated/inputs --out results/tier1_finnish_quagmire_iii83_20261012_fresh --stage prepare
    python scripts/tier1_finnish_quagmire_iii83.py --root . --input-root results/tier1_finnish_quagmire_iii83_20261012/generated/inputs --out results/tier1_finnish_quagmire_iii83_20261012_fresh --stage run

No regeneration was executed for this package. Actual corpus execution occurred once. Reading is a separate human/model action and is never regenerated automatically. For each small cohort, force UTF8 output, read generated/OUTPUTS.json with Get-Content -Raw -Encoding UTF8, select its exact IDs, and display each message.full without duplicating the embedded header/body/suffix fields. Header15 and body are the first15 events and the remainder; full UTF8 hashes bind the reading. Default Python-to-PowerShell stdout decoding can corrupt accents, so avoid that route or explicitly set UTF8 at both ends.

The optional own --stage show displays selected generated output and --stage read records only already-displayed IDs. --stage finalize separates read/no-coherence, unread UNKNOWN, and missing-key UNKNOWN. Never mark undisplayed/unread outputs as read or inferred gibberish. A fresh --out path is mandatory; the actual-access guard rejects a second actual process in an already-used package.

The four controls and immutable source/pins are in INPUTS/CONTROLS; exact nominal outcome accounting is ACCOUNTING; complete K7 values are in KEY_TRIAL_ROWS and generated/KEYS; books in generated/BOOKS. Every raw generated artifact and compact receipt is manifest-pinned. The source was held after final controls and canonical access.
