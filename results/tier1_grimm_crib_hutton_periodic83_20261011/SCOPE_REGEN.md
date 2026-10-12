# Scope and fresh regeneration

Dependencies: Python standard library. No random seed or network/source retrieval.
Run with exact metadata/input pins restored, including original mutable ledger/instruction snapshots.
FRESH_OUTPUT must be a NEW empty directory; historical run overwriting is rejected.

```powershell
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage prepare
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage run
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage show --start 0 --stop 9999
# Mark only candidate IDs actually read in full/header/body, retaining every character:
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage mark --ids GRMHC-001
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage finalize
```

If no complete key survives, omit show/mark. Surviving uninspected transcripts remain UNCLEAR.
INPUTS lists exact metadata dependencies; conditional canonical input is data/derived/messages.json.
No old CLI/module is executed. The earlier Hutton source was read only to confirm model and SOC/GEN scope.
All generated manifest paths are package-relative; gzip hashes concern raw compressed bytes, not LF.
Executed source is immutable after canonical access, preserved at generated/EXECUTED_SOURCE.py.

One fixed P identity book, two declared Hutton-style83 versions, L1..10, only unchanged GRM prefixes.
No keyword book/offset/normalization/alphabet change, null/scorer/fitted optimizer or source search.
All three member residual streams are checked against the first-member complete periodic key.
Comparisons include the other two members' firstL positions; post-key constraints count only t>=L.
Every available comparison is evaluated; first contradiction and all contradictory positions retained.
Common identical ciphertext openings duplicate constraints rather than independent evidence.
Primitive key aliases require actual divisor repetition of the full key; finite-prefix period is insufficient.
c0 metadata excluded; c1 text clock0, header15 carries evolving book and clock15 into body c16.
Ordinary full/from-header body text reencryption is distinct from numerical wire replay.
No Noita authorship or universal no-repeat/isomorphism/flatness/mod101 claim; zero historical word credit.
