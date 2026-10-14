Status: Tier1 seeded inverse complete effective body-key screen; no verified plaintext claim.

Python3.9+ standard library. Fresh known fixture seeds202610141700..1703.
The original five grimm_small_cribs source files remain immutable; generated/BODY_CRIBS is a new derived catalog.
Use a NEW output folder. No historical ignored epoch/audit inputs are required.

python scripts/tier1_seeded_inverse_deck.py --primary PRIMARY --out results/FRESH --mode controls
python scripts/tier1_seeded_inverse_deck.py --primary PRIMARY --out results/FRESH --mode prepare
python scripts/tier1_seeded_inverse_deck.py --primary PRIMARY --out results/FRESH --mode actual --root-approved
python scripts/tier1_seeded_inverse_deck.py --primary PRIMARY --out results/FRESH --mode verify

Actual needs separate launch approval, is never retried, and respects the October14 deadline.
Seed expansion is BZIP2(NFC(word).lower UTF8), seed1+CRC%2147483646,83 PM removal draws including size1.
No other hash, spelling, PRNG, sampler or transition-row expansion is used.
Header replay is by construction and has zero plaintext/key evidence credit.
Header firstcut0 is allowed; a body-first cut0 repeats c15 and is rejected.
Effective keys are(B,v); rho is erased, not recovered or counted as83aliases.
TRIALS is gzipped JSONL; other bulk/snapshot files are gzipped JSON.
Controls are known complete effective-key fixtures, not blind fitted-key recovery.

Saved-result finalization (no canonical read, cipher execution or scientific rerun):
Copy this FINALIZE.py beside a regenerated RESULT.json, then run:
python results/FRESH/FINALIZE.py --out results/FRESH
It verifies original pins, records eight literal rows and corrects this documentation-only seed-range typo.
