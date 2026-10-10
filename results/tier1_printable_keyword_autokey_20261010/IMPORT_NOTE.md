# Import and line-ending note - October 10, 2026

Status: import metadata only; no experimental rerun or algorithm change.

The experiment source has one CRLF pair among otherwise LF line endings.
Git normalizes that pair to LF.
The original INPUTS/RESULT pins continue to identify the executed source;
committed source differs only in line endings (UTF-8 BOM retained).

| Representation | Bytes | SHA-256 |
| --- | ---: | --- |
| Original script; ignored generated/ORIGINAL_SCRIPT.py | 25684 | a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9 |
| Git-normalized scripts/tier1_printable_keyword_autokey.py | 25683 | 21b0d84c4bff112aa5bcd445fd2a2823894f9a4f753e41850cbc3aea17274797 |

Normalizing CRLF to LF gives byte-for-byte identity with the staged source.
All generated count/transcript pins are unchanged. Regeneration command remains
in INPUTS and RESULT. Restore the exact original by inserting one CR byte before the LF at
zero-based byte offset 25682 in the normalized source; this was checked
byte-for-byte. Alternatively compare the normalized source hash in a fresh checkout.
The preserved original is ignored; only this note and the compact source are
committed. No plaintext, numerical result or manual assessment was changed.
