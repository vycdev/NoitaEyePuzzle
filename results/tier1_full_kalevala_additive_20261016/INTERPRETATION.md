#81 completed: no full PG7000 crib for the additive wheel

Status: completed Tier1 NOTHING, October16,2026. No decoder or readable text.

The single tested source hypothesis is that E1 c1..98 is any contiguous
98-character window of the archived Finnish Kalevala PG7000, under its exact
previously declared L/S formats. L retains uppercase NFC A-Z/ÅÄÖ; S replaces
other characters by spaces, collapses runs and trims. No word-boundary filter,
source wrapping, alternative edition, omission, spelling change or direction.
The fixed FI30 inventory is A-Z,ÅÄÖ,SPACE. L simply does not use SPACE.

The cipher is the historical arbitrary-card additive wheel: each plaintext
letter has a stationary distinct nonzero cut f; emit D[f] and rotate left f.
D can be ANY initial83-card permutation. This means equal ciphertext cards
require equal cumulative plaintext-cut sums modulo83. A homogeneous equation
space that forces any active f to0 is incompatible, regardless of D and the
other cuts. That necessity supplies the fast filter; no key assignment is fit.
It does not rely on a known numeric ciphertext alphabet or guessed keyword.
The frame is common reset atc1,c0metadata,15header events carried into body.

| Source format | Normalized characters | Windows checked | Filter survivors |
| --- | ---: | ---: | ---: |
| L, letters only |468,256|468,159|0|
| S, letters and collapsed SPACE |539,802|539,705|0|
| Total | |1,007,864|0|

The full compiled screen completed once at14:16:23UTC, in6.187s including
128 Python sample checks. No cap, unvisited window or unprocessed survivor.
There were0 full-model source trials, compatible partial maps, projections,
reading items, plaintext re-encryptions, fitted solver runs or SIGNAL.
Allnine are historically exposed; there is no message9 holdout claim.

This closes the stated complete98-window source/cipher/frame combination at
Tier1. It does NOT exclude Kalevala as a key, another edition/encoding/frame,
arbitrary Finnish plaintext, other deck actions, GAK/XGAK in general or all
Kalevala-derived ciphers. It changes none of13's earlier partial systems,
31's capped insertion work or38's other-involution possibilities.59 remains
its original24-tablet result; its local menu was not silently resumed.

## Verification and limits

Fresh public seeds81300..81303 retain59's partial-projection usefulness rule:
>=24 novel correct characters and a >=8-character contiguous span in3/4.
Observed totals141/176/168/196 and spans7/15/15/21 pass3/4. The firstfour old
public tablet98 control sources and the fixed repeated tail are unchanged;
only fresh complete known decks/cuts are sampled. These fixtures are not blind
and are not four full unknown83-card key recoveries.1766 literal/scatter/
coordinate event checks pass, all genuine windows are retained,256 fixed
synthetic-window decisions match the pure Python row-space calculation and
one contradictory constant window is rejected. Actual access followed PASS.

The C++ filter uses streaming row echelon reduction over F83; code0 means
survived, codej+1 means inventory letterj has a universally forcedzero cut.
The saved decision bytes cover every visited offset in order. The fixed64
evenly spaced offsets per actual format were checked by the pinned Python
RREF/quotient implementation.128/128 agree, including the named zero letter.
This is sample verification of a controlled full compiled screen, not a second
full proof of every rejection or an independent Tier2 review. No significance
claim or research-map entry follows from a negative Tier1 crib screen.

## Reproduction and preservation

Python3.12 standard library and Clang21.1.8 x86_64 MSVC target with C++17.
MANIFEST.json pins the wrapper/filter, pure13 dependency, two scientific
inputs, control pack, compact receipts and every owned ignored generated file.
Generated executables, binary packets/decisions, snapshots and empty projection
gzip remain ignored; no bulk text, executable or archive is added to Git.

Original commands, each run once:

```
python scripts/tier1_full_kalevala_additive.py controls
python scripts/tier1_full_kalevala_additive.py actual
```

The wrapper compiles the pinned filter using `clang++ -O3 -std=c++17` into
its owned generated directory. For fresh reproduction, copy the wrapper to a
new named source, change ONLY OUT to a new empty results directory and its
operational DEADLINE to a future authorized time. Record those edits. Keep
all input pins, cuts/format/frame/source rules, seeds and budgets unchanged;
actual only after controls PASS. Original executed sources and receipts are
immutable. Receipt timestamps, compiler absolute paths and gzip metadata can
differ; compare semantic results and decompressed gzip hashes where recorded.

Root implemented the screen; a read-only helper checked overlap and owned
no files. No private fixture, broad raw/results/scratch/truth scan, run_all,
download, login, Steam access, external post or new app task. No additional
editions, source menus, normalizations or phase/frame variants are launched.
