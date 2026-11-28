# Separator16 support membership in the SAT join

**With all 16 touched cards supplied at K24, jc1983-v1 read the English
practice deck and capped on Finnish.** The English key recovered all 1,027
characters after one renaming and re-encrypted all nine messages exactly.
The two-read ceiling gate stopped the partial and withheld tests. At K24,
the crib gives the equality pattern and the space class for the first 24
cells per message. [Ceiling receipt](../results/supportsat_1983_20261128/STAGE1.json)

| Full support at K24 | Result | CPU seconds | SAT conflicts | Moved arrows bound, initial → final | Reader sites bound, initial → final |
| --- | --- | ---: | ---: | ---: | ---: |
| EN1 | Exact read, 9/9 re-encrypted | 138.811 | 172,477 | 0 → 16 of 16 | 7 → 20 of 27 |
| FI1 | Capped, zero keys | 300.358 | 309,824 sampled | 3 → 9 of 16 | 18 → 19 of 27 |

The Finnish counters come from 297.938 solver CPU seconds, the last sample
before the CPU guard stopped the process. Both cases had all 67 fixed
positions bound initially. The native su1981-v1 ceiling fixed all 16 moved
arrows at the root on both decks and read in 0.063 English and 0.073 Finnish
CPU seconds. The SAT run used the support relative to the space reader, so
the ceiling gave it the rotation as well. [Native ceiling](MOVESUPPORT_20261128.md)

## Construction and verification

The incremental jc1966-v2 formula gained 83 membership literals with an
exactly-16 count. Each literal is true precisely when its position is
moved. A nonidentity arrow implies that both endpoints are in the support.
Returns of the same glyph during ordinary advances tie reader sites by a
cyclic offset. Comparing observations across one known space then requires
or forbids particular arrows. A table of candidate relative reader
placements lets a rejected arrow or support choice eliminate an entire
placement. CaDiCaL retains learned clauses across decisions and as the
formula grows to full messages. The step 1978 opening-tree clauses were
available by flag and off in the pilot. [Frozen rule](../results/supportsat_1983_20261128/FREEZE.json)

All 24 toy decks matched exhaustive physical enumeration across 168
comparisons, including baseline SAT, support clauses, the optional
opening-tree clauses, and supplied support with fixed or unknown rotation.
The unrestricted reference sets contained 407 keys. Every emitted key
replayed. The required K36 Finnish and K24 English baseline witnesses
matched their archived hashes and both read 1,027/1,027. Replay CPU was
30.763 seconds and 0.062 seconds, respectively. Two intake setup errors were
corrected before the successful baseline checks. The initial filename
inventory was broader than the named inputs used for all content reads.
[Intake](../results/supportsat_1983_20261128/STAGE0.json) ·
[Oracle](../results/supportsat_1983_20261128/TOYS.json)

## Partial and withheld support

The ceiling stopped all five partial runs and all four wrong partial
probes. The freeze preserved step 1982's exact subsets and left their
rotation free for a comparable trial. The following comparison therefore
contains only step 1982 measurements. [Earlier ladder](SUPPORTBRANCH_20261128.md)

| In-cards at K24 | EN1, sb1982-v1 | FI1, sb1982-v1 |
| --- | --- | --- |
| 12 | Capped, 600.000 CPU s, 12,079 conflicts | Exact read, 1.959 CPU s, 58 conflicts |
| 8 | Capped, 600.001 CPU s, 16,656 conflicts | Capped, 600.001 CPU s, 9,614 conflicts |
| 4 | Capped, 600.001 CPU s, 15,962 conflicts | Capped, 600.002 CPU s, 5,109 conflicts |
| Seven true and one wrong | Capped, 120.001 CPU s, 3,256 conflicts | Capped, 120.001 CPU s, 1,611 conflicts |

Withheld K24, controls, K18 and fresh plants stayed behind the gate.
The tracked withheld-support read stays at K36. The inputs were synthetic
and this pilot supplies no owner recovery-gate credit. The run began
03:44:37 UTC and sealed the ceiling at 03:56:56 UTC. [Tracked row](../results/supportsat_1983_20261128/TRACKED_ROW.json)

NEXT: Turn the native glyph-path propagator's contradictions into learned SAT clauses and retest the supplied-support ceiling on fresh synthetic decks.
