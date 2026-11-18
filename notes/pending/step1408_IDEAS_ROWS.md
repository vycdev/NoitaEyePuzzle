# SATMOVE83 step 1408

Both SAT encodings reproduced the readable Finnish control with all 83 names and nine moves supplied. The English pilot produced zero certificates, so the lower 83-card rungs stayed closed.

| Tier 1 hypothesis | Expected observation | Test | Result |
|---|---|---|---|
| Clause learning can clear the 83-card English full-text wall. | A legal English key with all names and nine moves supplied re-encrypts all nine messages. | Direct trajectory CNF and smaller CaDiCaL loop learning from failed glyph paths, with 600 s per variant. | UNCLEAR. Direct construction crossed 4 GiB. The smaller run capped with 179,792 conflicts and 16,044 trajectory clauses at its last checkpoint, with zero certificates. |
| An exact clause-learning solver can descend the exposed full-text oracle ladder. | An independently verified key at fewer supplied moves or names. | Compare exhaustive seven-card controls, saved 29-card English and 83-card Finnish controls, and deranged names before the English pilot. | The two toy sets and both historical hashes matched, deranged names were UNSAT, and both Finnish checks certified 1,027/1,027. The English stop rule left lower rungs unrun. |

| Date | Step | Solver | Model and supplied information | Known level | Result | Budget |
|---|---:|---|---|---|---|---|
| 2026-11-18 | 1408 | Direct and learned trajectory CaDiCaL encodings | L1249, 83 cards, 27 readers, 83 names, nine supplied moves | 100%, 1,027/1,027 | English 0/2. Finnish 2/2 control runs with one distinct plaintext and exact all-nine replay. | 600 s per English variant, 450 s per Finnish exactness check, 4 GiB RSS cap |

[Report](../SATMOVE83_20261118.md)
