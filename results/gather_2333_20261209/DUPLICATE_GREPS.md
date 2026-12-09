# Step 2333 — the duplicate control, as run

Every command below was run in the repository root with `date -u 2026-12-09T01:31:01Z`–`01:43:23Z` as the
clock. Only `grep` was used: no statistic was computed and nothing was evaluated at 83, 1,027, a window
length or a panel count. Counts are hit lines, not observations.

## 1. Candidate nouns against `notes/IDEAS.md`

```
for t in "follower set" "successor set" "contact number" "Hamming" "indel" "polyphon" \
         "ordered rack" "contiguous run" "periodic check" "every twenty"; do grep -ic "$t" notes/IDEAS.md; done
```

| term | hits |
| --- | --- |
| follower set | 0 |
| successor set | 0 |
| successors of | 0 |
| contact number | 0 |
| Hamming | 8 |
| indel | 9 |
| polyphon | 1 |
| ordered rack | 0 |
| contiguous run | 2 |
| periodic check | 0 |
| every twenty | 0 |
| twenty groups | 0 |
| successive label | 0 |
| label difference | 0 |
| final cell | 0 |
| last cell | 1 |
| final position | 1 (pattern `final position|final cell|closing cell`, one unrelated hit at I2264-4) |
| terminal label | 2 (both unrelated to the tail) |
| final label | 4 (all pipeline/report vocabulary, none about a cell) |
| interleav | 42 (one of them the 2284 fold's rejection of an interleaved head devise; the rest are cipher designs or `body-interleaved` solvers) |
| alternate letters | 1 |
| constant interval | 1 |
| null class | 2 (both `nuclear`/`null` false positives) |
| non-letter class | 1 (I2298-3) |
| signature | 53 (mostly the phrase "count signature" and the devise's typographic signature) |
| follower | 4 (I2304-6's follower constraint; I2300-3's follower tails; two unrelated) |

## 2. Candidate nouns against the syntheses and the shortlist

```
grep -in "follower" notes/gather/SYNTHESIS_*.md notes/GATHER_SHORTLIST.md
grep -in "interleav" notes/gather/SYNTHESIS_*.md notes/GATHER_SHORTLIST.md
grep -in "periodic" notes/gather/SYNTHESIS_*.md notes/GATHER_SHORTLIST.md
grep -in "signature" notes/gather/SYNTHESIS_*.md notes/GATHER_SHORTLIST.md
grep -in "parallel passage" notes/gather/SYNTHESIS_*.md notes/GATHER_SHORTLIST.md
```

| term | result |
| --- | --- |
| follower | SYNTHESIS_opening p. 577 (`I2300-3`, five family-exclusive followers) and shortlist 232; **no partition by successor sets** |
| interleav | **no hit** in any synthesis or the shortlist |
| periodic | shortlist only, and only the calendar-periodicity row `I2256-5` |
| signature | SYNTHESIS_norepeat_labels ("count signature") and SYNTHESIS_opening (the devise's typographic signature); **no last-cell signature** |
| parallel passage | SYNTHESIS_windows_sets line 345, the synonym screen's own term list; **no constant-interval test** |

## 3. Quotes grepped back to their source notes

```
grep -c "follower set of a symbol is the union of the pools" notes/gather/GATHER_2326.md
grep -c "checked positionally every twenty groups" notes/gather/GATHER_2283.md
grep -c "A check that is \*interleaved\*, not terminal" notes/gather/GATHER_2283.md
grep -c "an optional \*personal\* signature" notes/gather/GATHER_2283.md
grep -c "A devise may itself be an \*\*interleaved cipher\*\*" notes/gather/GATHER_2284.md
grep -c "A lone half of a series keeps every other member" notes/gather/GATHER_2284.md
grep -c "The constant separation both aligns the texts" notes/gather/GATHER_2286.md
```

Each returned **1**. The full text of F2326-15 and F2286-48 was re-read at the clock reading 01:38:08 before
being quoted.

## 4. The 2284 rejection that constrains P4

```
grep -in "interleav" notes/IDEAS.md
```

Line 619 of `notes/IDEAS.md` records the 2284 fold's reason: an "interleaved-cipher devise cannot be tested
on a two-position head". The row offered here (I2333-4) is about the 24-cell shared opening of the
three-panel group, not the two-position head, and the note says so explicitly.
