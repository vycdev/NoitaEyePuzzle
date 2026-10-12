Running-book83 reproducibility (Python3 standard library; no network or downloaded code).

Use this final script with a fresh, nonexistent or empty output package:
python scripts/tier1_crib_running_book83.py --stage prepare --main-root . --out results/tier1_crib_running_book83_fresh
python scripts/tier1_crib_running_book83.py --stage run --main-root . --out results/tier1_crib_running_book83_fresh
python scripts/tier1_crib_running_book83.py --stage verify --main-root . --out results/tier1_crib_running_book83_fresh

Prepare uses only exact allowlisted metadata/books and synthetic controls. Run opens canonical messages once only after verifying controls, source and every input snapshot. Verify reads only this output package and this own script, never canonical inputs, and performs no cipher search. Never use --run on a completed package; output receipts are immutable after its single run. The interrupted source snapshot belongs only to the recovered original run and is not necessary for fresh regeneration.

All offsets are zero-based Unicode character positions in the COMPLETE normalized source, including cached Gutenberg headers/footers. Original UTF8 bytes remain pinned. Whitespace runs become SPACE, without strip; NFC and optional NFC uppercase are the only source transforms. Source remainder equality, rather than136-symbol equality, is the sole key alias rule. Unsupported symbols block windows. No generated plaintext is claimed read by this program; any nonempty candidate output is a handoff for actual reading.
