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

## 5. Second sitting: the sixth candidate, the routes, and the held-work check

Run between `date -u` 02:05:08 and 02:22:59. `grep` only; no statistic computed, nothing evaluated at 83,
1,027, a window length or a panel count.

### 5a. Candidate 6 (`I2333-6`, editorial suppression)

```
grep -ic "editorial" notes/IDEAS.md
grep -ic "suppress" notes/IDEAS.md
grep -ic "replacement" notes/GATHER_SHORTLIST.md
grep -in "successor" notes/GATHER_SHORTLIST.md
```

| term | hits | verdict |
| --- | --- | --- |
| editorial (IDEAS.md) | 10 | read line by line: splits (`I2301-8`), a source edition (`I2274-24`), a press row, a tree census and a label-synopsis step; none is a replacement set |
| suppress (IDEAS.md) | 61, of which 15 also match `double` or `repeat` | the 15 are deck-law and practice wording (e.g. "strong suppression of repeats at odd spacings"); none describes an editorial repair of a would-be double |
| replacement (SHORTLIST) | 0 | — |
| successor (SHORTLIST) | 5 | `I2301-9` (label 66), `I2298-7` ("per-label successor counts may be too small"), `I2300-3` (five labels), plus two prose uses; none is this test |

Nearest neighbour recorded in the note: `I2257-18`.

### 5b. The six key nouns of candidates 1–6 against the three syntheses

```
for t in "follower set" "reserved class" "last cell" "interleav" "constant interval" "replacement"; do
  grep -ic "$t" notes/gather/SYNTHESIS_*.md; done
```

| term | hits | verdict |
| --- | --- | --- |
| follower set | 0 in the syntheses | new |
| reserved class | 0 in the syntheses, 2 in `GATHER_SHORTLIST` (`I2292-1`) | near neighbour, recorded in Limits |
| last cell | 2 (opening synthesis: "no live cheap test reads the last cell") | supports `I2333-3` |
| interleav | 0 | new |
| constant interval | 0 | new |
| replacement | 4 (norepeat synthesis: M9 "arithmetic replacement", C8's alias budget, two prose uses) | none is the successor lump |

The counts above are raw hit lines and include false hits; the verdict column is what was read, not what was
counted. Three of these counts were mis-stated on the first writing of this file and were corrected against a
re-run before the note was committed.

### 5c. Candidate 18, struck: the reading-order filter

```
grep -in "order-relative|reading.order (and|under).*double" notes/IDEAS.md notes/GATHER_SHORTLIST.md
```

One hit, an unrelated replay line. The candidate then failed on evidence, not on duplication:
`grep -n "L19" notes/gather/SYNTHESIS_norepeat_labels.md` → the prose row `PR2291-A`, where "the same
glyphs read by five alternative traversals carry 6, 5, 0, 0 and 0 adjacent doubles".

### 5d. Held-work check on every proposed route (the check that withdrew two)

```
for t in "Repetition Distances" "desert diamond" "longest previous factor" "adjacent-geometry solvers" \
         "EyeCounting" "corpus/files" "Mathematical Model of the Eye" "Black Chamber"; do
  grep -rl "$t" notes/gather/*.md; done
grep -rn "Josse" notes/gather/*.md
```

| route | later-note hits | outcome |
| --- | --- | --- |
| parameterized LZ | only 2240 | kept (R8) |
| Repetition Distances / desert diamond | only 2251 | kept (R9) |
| 175-image album | 2204 only | kept (R10) |
| Reading_Orders.png / EyeCounting.Gif | 2179, 2205 | kept (R11) |
| eye-vibe adjacent-geometry solvers | only 2297 | kept (R12) |
| `corpus/files` | 2231, 2300 | kept (R13) |
| Yardley fixed-opening case | 2272 (and 2280 for a different copy) | kept (R14), cost is a re-read |
| *Mathematical Model of the Eye Glyphs* | held at `S2258-7` (2258) | **withdrawn** |
| Lasry, Josse 2023 | held at `S2136-5` (2136), confirmed by 2326 | **withdrawn** |

### 5e. The mechanical prediction screen

```
for f in GATHER_*.md (2161–2331, excluding 2329/2332/2333); do
  awk -F'|' '/^\| *F[0-9]{4}-/ { l=$3; w=$(NF-1);
    if (w ~ /would|should|predict|must |If /) if (l ~ /glyph|label|window|repeat|split|opening|isomorph|East|West|panel/)
      print $2, substr(w,1,130) }' "$f"; done
```

Twenty-one notes returned hits, thirty-nine hit lines in all:
`2200`(1) `2205`(2) `2211`(1) `2215`(7) `2218`(2) `2219`(1) `2224`(2) `2226`(2) `2229`(1) `2232`(3) `2238`(1)
`2240`(3) `2248`(1) `2250`(2) `2251`(5) `2253`(1) `2261`(1) `2288`(2) `2291`(1) `2296`(1) `2326`(1).
Two of those notes had not been read in the first sitting (`2205`, `2226`); `2198` was reached with a
case-insensitive variant of the same screen, and `2272` was found by the separate routes scan described in
5d, not by this screen at all. Every hit in the other eighteen notes was maker-side, press-side, a community
corner or a row already held. An earlier
version of this paragraph said "eleven notes"; the count was re-run and corrected before the commit.

## 6. Third sitting: the held-work check and the quote controls

Every command is a literal `grep -c` against the cited note; none evaluates an expression.

```
grep -c "The ~210 unphotographed pages"        notes/gather/GATHER_2218.md   -> 1
grep -c "the donation is 81 loose pages plus 146" notes/gather/GATHER_2218.md -> 1
grep -c "the only one that keeps Lymm's January eight-glyph pattern" notes/gather/GATHER_2288.md -> 1
grep -c "the glyph printed"                    notes/gather/GATHER_2288.md   -> 1
grep -c "the corpus's own lead ledger"         notes/gather/GATHER_2297.md   -> 1
grep -c "a corpus index/lead list, not a report" notes/gather/GATHER_2294.md -> 1
```

**Held-work check that withdrew `open-leads.md`.** The two statements above are the contradiction: 2294 says
the file is "not opened beyond its size", 2297 says it was read "in full for the header, `!Fi`-echo and `BEXIT`".
The file is therefore partly opened and is not counted as a route. Eight further candidate routes fell in the
third sitting: four to the closed corners named in `RESEARCH_STATE.md` (chancery/devise, signal procedure), two
to a maker-side or press-side subject, and two to a later note's statement that the body had been read.

**Duplicate control for the one struck candidate — it fired.**

```
grep -n "raw 130\|band order" notes/IDEAS.md  -> 1 hit, line 497:
| I2288-7 | One glyph decides East 3's band order ... the three orders predict different values after raw 129.
         | ... 30 min, needs an image read (forbidden here) | unrun |
```

So the candidate is already on the ledger, at `I2288-7`, in almost the same words, and the strike is a genuine
duplicate rather than a rule decision. That is the noun-grep control working as the brief intends; the note's
Struck table was corrected to cite `I2288-7` after this grep.
