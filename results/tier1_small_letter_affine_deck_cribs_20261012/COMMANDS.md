Python3.9+ standard library,no seed. Mandatory primary --root.
Fresh prepare:
python scripts/tier1_small_letter_affine_deck_cribs.py --root . --out results/tier1_small_letter_affine_deck_cribs_FRESH --stage prepare
Only after explicit root launch approval:
python scripts/tier1_small_letter_affine_deck_cribs.py --root . --out results/tier1_small_letter_affine_deck_cribs_FRESH --stage run --launch-approved
Verify saved artifact bytes/data without original/canonical input reread:
python scripts/tier1_small_letter_affine_deck_cribs.py --out results/tier1_small_letter_affine_deck_cribs_20261012 --stage verify
