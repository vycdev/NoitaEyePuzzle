#70 continuous lumikki expansion: support obstruction

Status: completed Tier1 NOTHING in this ONE literal recipe, October16,2026.
No plaintext/SIGNAL/key recovery. No broader GAK or RNG exclusion.

Literal ASCII lumikki -> CRC-32/BZIP2 -> state=1+crc mod2147483646.
Park-Miller16807 advance before every draw, including size1; retained binary64
removal sampler builds initial83-card D0, then continues without reseeding
for82 nonhead Q indices. Q=[0]+that second permutation. Total165 advances.
Ordinary plaintext characters have stationary injective cuts j_p in1..82:
emit D[j],swap0,j,gather Q, same reset/c0metadata/c1text/header15carry.
Four small inventories remain fixed; their order does not fix action cuts.

The exact coupling is guessed. mvelzel's public lumikki CRC finding motivates
the literal only; it authenticates neither RNG seed fold nor action schedule.
Prior joint word keying existed, but used different deck/shuffle derivations.
Prior29 fixed inverse-J Q,39 fixed identity D0, and older continuous XGAK
used per-position rows. No prior negative is transferred by verbal similarity.

Four public given-key controls, seeds70300..70303, pass682 independent scatter/
gather state events and168 uncribbed tail characters. Their known text includes
the full alphabet plus the unchanged source prefix (125/128/129/132chars).
They test exact propagation/UNKNOWN-gap behavior, not the sufficiency of98
real guessed characters or blind key recovery. CRC bitwise/table implementations
agree, and all165 draw records match the retained positive-floor/index oracle.
First83 cards also match the retained seeded_book. Zero-cut and conflicting
partial-bijection negatives pass. No prior solver/actual mode is imported.

| Single literal expansion | Value |
| --- | --- |
| UTF8 |6c756d696b6b69 |
| BZIP2 CRC |1955002028 |
| Initial seed |1955002029 |
| State after D0 |397209205 |
| State after Q |378848463 |
| D0 bytes SHA256 |c148208ad0e3a2def636fe8a8d4c1ce996988b10b02e7596a16654b9bc21db49 |
| Q bytes SHA256 |674016d02c80466a1e9610782b254223ee523a79cb3647ea9604f278222e4a3c |

The one actual E1 trace requires **59 distinct nonzero cuts** over98 events.
Any stationary one-cut-per-character model with<=34 characters can use at
most34 cuts. The exact tuple therefore fails allfour inventories without
needing a crib. Independent scatter cut replay matches all98 states and wire
events; that numerical replay does not decode characters.

0 other-message trajectories, source/crib tests, partial maps, reading arrays,
strings or ordinary plaintext reencryption. No unknown entries were filled.
No additional word/seed/rotation/frame/shuffle trial follows this result.
Every D0/Q/card-label/action adaptation outside this recipe remains outside
the negative, including arbitrary GAK and another lumikki interpretation.

## Reproduction

Python3.12 standard library. The driver pins two historical sources and selects
only pure CRC/removal/seeded_book AST definitions; it does not import their
control/recovery modes or access their truth files. The public54 source pack
is used only in controls; regenerate via its MANIFEST if absent.

```powershell
python scripts/tier1_continuous_seed_gak.py prepare
python scripts/tier1_continuous_seed_gak.py actual
```

Receipts are write-once. For a new reproduction after the operational deadline,
import the unchanged driver, set OUT to a NEW workspace generated/reproduction
directory and DEADLINE to a future timezone-aware UTC limit. Preserve literal,
seeds, advance timing, source pins, action rule and frame. Call prepare(), then
actual() only on PASS. MANIFEST pins source/snapshot/inputs/receipts/bulk.
KEY retains both full permutations and every RNG draw; CUT_TRACES retains
all98 forced cuts. Empty TRIALS/READING_SPANS/bulk establish no later stage ran.
