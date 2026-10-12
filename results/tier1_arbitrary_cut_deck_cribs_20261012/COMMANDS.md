Python3.9+ standard library; fixed control seeds270701..270704.
Use a new owned output directory; actual stage requires explicit root authorization.

python scripts/tier1_arbitrary_cut_deck_cribs.py --root "C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle" --input-root results/tier1_arbitrary_cut_deck_cribs_20261012/generated/inputs --out results/tier1_arbitrary_cut_deck_cribs_20261012/generated/fresh-regeneration --stage prepare
python scripts/tier1_arbitrary_cut_deck_cribs.py --root "C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle" --input-root results/tier1_arbitrary_cut_deck_cribs_20261012/generated/inputs --out results/tier1_arbitrary_cut_deck_cribs_20261012/generated/fresh-regeneration --stage run --approval ROOT_APPROVED
Actual regeneration also needs the raw-pinned canonical file in primary root.
No regeneration is executed by this receipt.
