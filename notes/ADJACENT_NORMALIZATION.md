# Normalized-alphabet two-gap bound

The 83-card adjacent-swap model excludes 62 of the previously declared 114
character maps under each of the two frozen normalizations. This is an exact
necessary condition, not a recovered cipher or plaintext. Run:

```text
python scripts/adjacent_normalization_bound.py
```

The input is the archived numeric CSV, SHA256
2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4.
Remove one leading marker per panel. Only the first eight bodies, 914 events,
enter the bound; the ninth is not used. No installed game, source recount,
solver, key search, common reset or matching-motif assumption is needed.

## Exact premise and witness

The same character map and normalization must describe all eight body
plaintexts. Letters-only permits A-Z and no space rank. Collapsed-space
normalization permits A-Z plus single spaces, so it never permits two
consecutive rank0 spaces. Each character has exactly one rank: space0 and
letter ordinal j at (b+sign*j) mod83. All 114 injective maps are retained;
rank1 is excluded only for later events by the observed lack of adjacent
ciphertext repeats. Physical first ranks remain free.

After c[i-2] is emitted, its card sits at relative position1. If the next
rank a is zero, swapping slots0/1 moves that card to0. For a>=2, rotating
left a moves it to84-a, a position unaffected by the swap. Thus the next
rank b emits it again exactly when (a,b)=(0,0) or a+b=84. Both ranks differ
from1 because the two observed adjacent output pairs are unequal.

West2 body indices [20,21,22], full indices [21,22,23], contain [12,21,12].
This requires an admissible return pair. There are five such observations
in the first eight bodies. East1 alone has none: this proof cannot reject
an isolated East1 word if its map need not apply to the other bodies.

Letters-only cannot use00; collapsed-space text cannot use00 either.
Consequently, a letter-rank interval must contain ranks summing to84.
Exactly plus_b17 through plus_b42 and minus_b42 through minus_b67 remain:
52 ordered maps, or26 unordered supports. The other62 ordered maps fail
under each normalization. Surviving maps are not certified keys or texts.

## Implications for the local archive

The unchanged [map/context archive](ADJACENT_LOCAL_FAMILY.md) contains14
local map/fragment pairs at20 source offsets. Eight pairs at14 offsets
cannot extend under this common normalized-alphabet premise. All three
letters-only pairs fail; six collapsed-space pairs at six offsets remain.
The original plus_b33 ASCII map is not excluded by this bound.

The sole maximal local-context pass, candidate19 under minus_b70, uses
letter ranks45..70. No two letter ranks in that interval sum to84; its
only possible two-gap return would require consecutive spaces. Its
eleven-character local capacity pass stays true, while its extension to
the same normalized alphabet across all eight bodies is excluded. This
does not exclude a fragment with a different surrounding alphabet or
unnormalized repeated spaces, and does not identify the intended source.

## Verification

The default rebuild performs559,284 literal absolute-ring three-event
checks, covering every physical first rank at N3/5/11/83, plus6,724
relabeled rank-pair controls. Another512 normalization controls compare
character scanning with the specified regex and check the no00 premise.
Positive nonzero return pairs and the invalidating repeated-space case
are explicit controls. An independent implementation importing no
producer verifies159,848 materialized pair cases, all228 map/policy rows,
the five raw witnesses and all20 original context records unchanged.
Its local audit is scratch/audit_normalization_bound.py.

The independent remote checkout caught a summary-key ordering bug in the
initial256d330 checkpoint. Sorting the deduplicated pair Counter fixes
serialization without changing any map, witness or count. Eight separate
Python processes with different hash seeds now produce identical bytes.
The corrected result SHA256 is
9c21cc44e17486922e1ab733c1d17caeb87dec74d5e12238deda5c4fa616a2b2.

The bound does not cover other maps, character units, alphabets or state
updates. No Eye key or plaintext is recovered; the all-nine solve is active.
