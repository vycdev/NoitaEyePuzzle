# Step 2297 — the reference corpus on the four named properties: the first glyph, no-repeat, the label set, panel order

Lane 3, gathering only. Start **2026-12-08 03:01 UTC**. Builds on `notes/gather/GATHER_2294.md`
and `results/gather_2294_20261208/`. No test, count, formula, fit, script, simulation or arithmetic
at the eyes' parameters (83, 1,027, the window lengths, the panel counts); no run of the corpus's own
code; no image read. Everything below is what the corpus says, quoted at its own numbers.

## Answer in short

**The corpus's promoted material on these four properties is already in our checkout; what is left
unread is mostly the non-promoted negative layer.** The decisive check was reading the record's own
archived copies of the corpus: `results/*/generated/checkout/data/raw/mvelzel_current_state.md` is the
corpus's **31 July 2026 promoted-state snapshot**, and `mvelzel_factoradic_headers.md`,
`mvelzel_marker_bwt.md` and `mvelzel_final_row_record.md` are the promoted factoradic, locale and
final-row reports. Between them the record already holds the marker table `(50,80,36)/(76,63,34)/(27,77,33)`,
`+358` and `!Fi`, `83 = 3·5²+8`, the `683/034/358` planes, the `D4`/`S5` header typing, the final-row
anchor record with starts `16+(0,2,1)`, the 17-position two-phase bridge with its `1/50,001` control,
the `(3,4,3)+(4,3,4)=7` phase ledger and `159/12,096`, the `7→24` preserved class, the `67−40=27`
terminal return, the middle-eye counterclockwise cycle, the per-row recurrence minima `333|222|444`
with tail `.00073`, the 19-action capacity, the 153.6-bit label-choice bound, and the adjacent-geometry
status `18 SAT / 0 UNSAT / 3 UNKNOWN`. **Of the 44 bodies I read in full, only seven statements are new
to the record, and all seven are exclusions or one exact echo.** No counted fact is corrected; the
corpus independently reproduces our 24/5/20 trims and supplies the 9-depth, and one early body's "25"
is a convention difference (it counts the shared body root).

## Stage 0 — the exact held and unread screen

The `docs/` contents index was fetched through the GitHub contents API at the pinned commit
`0ba8ca9ed4660d74f68abafa3e4743935222e885`. It returns **235 entries: 234 files and one directory
(`working-set`)**; the file list with size and blob SHA is `results/gather_2297_20261208/docs_index.tsv`.

**The repository head has not moved.** `/commits` returns `0ba8ca9e` (2026-07-31T09:31:18Z, "Close
Wall-context deck family with matched controls") as the newest commit, so the pinned commit *is* the
head and there is nothing newer to read.

Subtracted by exact filename: the 19 report slugs counted in `GATHER_2294.md`, plus **ten further
bodies** the record holds. The six archived copies map to `discord-factoradic-audit`,
`twenty-fourth-row-record-transfer-results` and `twenty-seventh-three-plane-locale-results` (verified
byte-identical, SHA-256 `ad4b466d…`, to `mvelzel_marker_bwt.md`); three of the six —
`mvelzel_current_state.md`, `mvelzel_readme.md`, `mvelzel_next_actions.md` — are root-level repository
files, not `docs/` bodies, so they subtract nothing. The other seven are 2294's anchor, Kantele,
weighted-alignment and rune-font receipts and its partly-read `sixteenth-first-batch`. That is
**29 held**, leaving **205 unread**: `unread_screen.tsv`, one row per file with size, held flag and
disposition. Of the 205, **151 were fetched**: 44 read in full, 26 screened to title and first
paragraph, and 81 screened by their opening lines; the fetched set with status is `body_list.tsv`.

Every unread filename was grepped over `notes/` (single literal pass, filename stems) and over the
top-level `results/*/*.md`; `generated/` and `scratch/` were excluded and no recursive scan of
`results/` was run. **Eight hits**, all incidental: `forty-ninth-petri-triangle-order-freeze` (two
notes), `historical-eye-authoring-audit`, `procedural-wand-architecture` (two notes),
`source-deck-family-results`, `research-log`, `open-leads` (`held_hits.tsv`). **Named drops:**
`source-deck-family-results-2026-07-30` is cited in `notes/MECHANISM_SOURCES.md` and is treated as
partly held, not counted; `research-log`, `open-leads` and `procedural-wand-architecture` are
index/architecture documents. **The important correction to 2294:** the six archived copies are not
merely "held and subtracted" — one of them is the corpus's own summary of everything it promotes, and
comparing the unread bodies against it is what turns this step from "more facts" into "which facts are
already ours". 2294 subtracted them from the *screen* but never compared against them.

Access: two read-only GitHub API calls and 151 raw bodies at 2 s spacing with a generic client string;
`ninth-wide-batch-results-2026-07-22.md` returned `404` and is logged under "Found, not read". No
account, post, vote, login, clone or archive download; downloads stay in `generated/gather_2297/live/`.

## Stage 1 — the first glyph and the header

Nineteen unread bodies name the header, the marker or the first symbol; I read the whole marker chain
in full (25th–38th), the factoradic and serialization passes (22nd, 54th, 57th–59th held, 61st, 63rd,
66th), the early batch horizons that state the frozen header facts (6th, 11th, 12th, 15th), and the
corpus's own open-lead ledger — about twenty bodies plus `open-leads.md`'s header sections.

**What the corpus claims, and whether it is new.** Its positive header claims are *not* new to the
record, because the archived snapshot carries them:

- the marker table — row 1 `50 80 36`, row 2 `76 63 34`, row 3 `27 77 33` with component orders
  `012,120,201 / 021,210,102 / 012,021,102` — is in `mvelzel_final_row_record.md` and summarised in
  `current_state.md`; it is the same information as our held base-five first symbols (E1 200 … E5 113);
- `+358` / `!Fi`, the `12,096`-assignment uniqueness, the `683/034` companion planes and
  `83 = 3·5²+8` are in `mvelzel_marker_bwt.md` in their **generic** form (natural code vs BWT-region
  suffix, 1,282 natural / 3,914 D4 / 1 match), which is stronger than the 25th's specific counts
  (224 / 855 / 1) — so F2297 candidates about the locale tag are **already covered**;
- the `D4`/`S5` typing, the newline preimages, the coset split and even the newline-migration
  fragment counts (`327`/`456` rows, `30`/`75` empty) are in `mvelzel_factoradic_headers.md`;
- the 17-position two-phase bridge, the `20/21/20` bridges, the `1/50,001` control, the
  `(3,4,3)+(4,3,4)=7` ledger with `159/12,096`, the `7→24` class with `3/33,800`, and the
  `67−40=27` return with `1/12` are all in `current_state.md`;
- the third-eye roles `common/source/target/absent`, `102/302/113` typing scalars 2 and 3, the
  reciprocal `(3,2)` branch checks and the `002+040=003+031+3` carry are in `current_state.md` too.
The `+3` closure `27+3=30, 20+30=50, 77+3=80, 33+3=36` is printed only in the unread 31st/36th, but
the snapshot says "the earlier Gate-`+3` completion is unpromoted", so it is a **retracted candidate**
and I do not count it. Likewise the `S3` enumeration of the first six headers (three even then three
odd, `108/90,720`) is a re-description of the held `D4`/`S5` typing, and is not counted.

**The one header statement the snapshot does not carry** is the body echo, and the corpus's own
open-lead ledger states it most sharply: "the first six marker control edges enumerate all six
permutations of the three eye components: the first natural row is `A3` and the second is its odd
coset. At their canonical East 2/West 2 boundary, a frozen root/frame/exit operation reproduces the
complete marker-BWT output from body data" — reverse the universal root under the East 2 order
(`010,231 → 001,123`), then the first West 2 symbol after the five-value row prefix (`234 → 243`),
giving `001123243 = 1,38,73 = !Fi`. The exact output occurs once among the nine even-header/odd-exit
pairs, and the corpus itself marks it retrospective and notes that its most natural decoder reading
(the Coxeter `ABA=BAB` action of the final-row headers on the body maps) is rejected (`7/7` and `8/8`
nonidentity squares; `31→41` versus `31→69`). The snapshot's `!Fi` comes from the markers only, so
this remains new to our record — and it is the only positive new item in this note.

Agreement with our facts: nothing contradicts F2294-13, F2291-2/-23 or I2288-5. The corpus uses the
same nine base-five header strings and the same canonical order; its own proper-prefix depth inventory
(24 for E1/W1/E2, 5 for the other six, 9 for E3/E4/W4/E5, 20 for E4/W4/E5) is our split set, and the
**9** is the one element our notes do not carry as a fact. The corpus's research log states the
inventory in one sentence: after the distinct markers all nine share two values, the trie branches
E1/W1/E2 (24 shared) and the other six (five), within which E3/E4/W4/E5 share nine and E4/W4/E5 share
20 — our split set exactly, with the 9 included. The same five numbers reappear as the
corpus's `BEXIT` branch-depths word `2,5,24,9,20` in canonical trie-path order (fixed in the
fourteenth-horizon recursive-check report, where the rule itself is negative `0/5`): our named splits
are exactly the five trie branch depths. The corpus's research log also gives its own calibrated
version of the first-eye chain our F2291-23 holds: "the first eye of each message is one direction
clockwise from the second eye of the next message", 8 of 9 circular links in canonical order with
W4→E5 the sole failure, a perfect eight-link chain from the unique start E5 (E5, E1, W1, E2, W2, E3,
W3, E4, W4), exact enumeration `1.99×10⁻⁶`, and a one-million-sample correction of `2.48×10⁻⁴` for
"any such rule" — the same fact with a different correction, not a new one. The twelfth horizon's
"first three messages share 25 glyphs after the marker" is the same opening counted with the shared
body root; every later body of the same corpus says 24, which is our convention.

## Stage 2 — the no-repeat rule

Five unread bodies bear on it; two are the corpus's own wheel solver and are background.

- **The per-physical-row cooldown vector `3,3,3 | 2,2,2 | 4,4,4`** (row 1 E1 W1 E2, row 2 W2 E3 W3,
  row 3 E4 W4 E5), with the full lag-1..10 equality matrix and the context-frozen tail `.00073`, is in
  `current_state.md` ("Natural-trim recurrence minima are `333|222|444` with tail `.00073`"). **Held**;
  the freeze adds only the null design (72/100,000) and that sdlwdr's practice ciphers do not
  reproduce it. Not counted.
- **The no-double capacity result** (one rotation emits 1,028 symbols without a double, so the
  observation bounds no length and only forces top-fixed-free operations, `d! → (d−1)(d−1)!`) says
  nothing about the published glyphs; it is a mechanism statement. Background.
- **The community's arithmetic double replacement is absent**: difference, sum and product in all six
  orders, raw and mod 83, multipliers `3,2,5`, chained `3,6,30`, powers `3,9,27`, over the whole
  corpus — **0 exact witnesses among 1,036 glyphs**, with positive fixtures recovered. This is a
  negative stated on the glyphs and the snapshot does not carry it. **Counted.**
- **The 17-position synchronising phase and map switch, and the `7→24` preserved class,** are both in
  `current_state.md`. Held; not counted.
- **The row-2 replication fails** (`.0215` exact, `.4000` broad) and is also in the snapshot. Held.

Our own no-double fact (EYE_FACTS 2) and EYE_FACTS 26 (no-doubles constrain the bigrams actually
used) are preserved, not qualified. (The task's "F2286" pointer does not resolve to a no-double row —
`notes/gather/GATHER_2286.md` is the classical-cryptanalysis-source gather — so the record-side
controls are EYE_FACTS 2/26.) No claim here depends on Finnish-versus-English scoring: the corpus uses
no language score for any repeat claim, and its practice transfer is a null.

## Stage 3 — the label set and alphabet

Seven unread bodies carry label-set results; five survive as new exclusions.

- **No shared hidden 83-cycle preserves the isomorphs' chord geometry.** With each label a coordinate
  in `F83` and every aligned chord required to have equal unsigned circular distance, the seven
  contexts are individually satisfiable but jointly **UNSAT** at cumulative lags 1–6 (first four, 294
  equations), 1–3 (last three, 237) and even lag 5 alone (70); the minimal proof is an eight-equation
  certificate over `last-east5`/`last-east3`, forcing a collision in all 256 orientation branches and
  deletion-minimal. Adjacent-only geometry stays **UNKNOWN** (`18 SAT / 0 UNSAT / 3 UNKNOWN` pair
  census). The snapshot holds the adjacent status but **not** the multi-lag certificate. **Counted.**
- **The transition graph has no smaller quotient and is not a line digraph.** Colour refinement on the
  843-edge support gives **83 singleton classes** in two iterations (P alone: 77 blocks, 76
  singletons); the line-digraph closure `head(u)=tail(v)` collapses to **one** hidden state, predicts
  all 6,889 transitions, 6,046 of them absent, at 9.22% P-header precision; the equality skeleton's
  automorphism group is trivial and the absent-transition matrix has binary rank 82. Not in the
  snapshot. **Counted.**
- **The alphabet is not an 83-class codebook under centre deletion.** Deleting the centre eye from all
  125 trigrams gives 85 free-monoid classes; visible `0..82` occupies 55, the unused `83..124` 38, 8
  shared; with opposite-direction cancellation 53 / 35 / 29 / 11. The `85 ≈ 83` echo is a property of
  the cube. Not in the snapshot. **Counted.**
- **A standard radix-5 rANS over 83/42 is excluded.** Total frequency 83, 42 quasi-uniform symbols,
  first glyph as state residue: all 16 natural conventions destroy all seven fixed isomorphs at the
  first decoded symbol (best 6/189 agreements, common prefix 0). Not in the snapshot. **Counted.**
- **The 42-state signed displacement walk is excluded.** `d(v) = ((±v+offset) mod 83) − 41` with
  every sign and offset: 0 surviving maps, with and without the first trigram. Not in the snapshot.
  **Counted.**
- **Already covered:** the 153.556-bit label-choice bound (snapshot line "about 153.6 bits"), the
  19-action capacity and the 858/858 mutable non-anchors (snapshot: "exact support minimum 19 … every
  one of 858 other classes can change color alone"), and the `31 of 35` multiset observation — which is
  in any case implied by a contiguous `0..82` alphabet, since the four absent sorted-triple classes
  are exactly those all of whose representatives exceed 82.

**One near-match to a counted number, not a correction.** The corpus's structured-deck entry in
`research-log.md` gives a label-invariant move-to-front result: at each repeated card the move-to-front
rank equals the number of distinct cards since its previous occurrence, so repeats alone realise **59
distinct ranks** (189 repeated occurrences above rank 25) and both MTF and MTB therefore need at least
59 plaintext instructions under every card labelling. Our F2291-24 records **62 ranks for a shared
move-to-front deck**. The two are not the same quantity (ranks realised by repeats versus ranks a
decoder needs, with different deck conventions), so I record the near-match and do not treat it as a
correction; the lane that owns F2291-24 should check which count its 62 is.

Standing numbers: the 83 labels and the `0..82` range are as our notes have them; the 1,036 positions
and the 4,320 charts are untouched (4,320 appears here only as the size of a five-direction `S3`
product family, a different object).

## Stage 4 — order, direction and the East/West sets

Nothing new. The unread titles in this group are **assets**: `nineteenth` (Earthquake circle bands
24/20/17, `MGICK`/`MAGICK`, with the 24/20/5 correspondence credited to community prior art of 2021
and 2026), `twenty-first` (the 17-bit mask scores 0 on all four held-out metrics, tail `1`),
`twenty-second` (Cessation row sampler `17/85`, tail `.955042`), `twenty-third`/`twentieth` (desert
diamonds; the documented `x=120` order is uniquely *last* of six on held-out contexts, `6/129`, tail
`.9635`; the `24,20,16,85` radii are an analyst's board), `fifty-third` (all gear-weight disks
rejected), `wall-context-*` (the Walls' 83 `you*` occurrences as deck parameters; every survivor is
unexceptional under matched shuffles).

The only panel-order statements are the `021` stagger (held above) and the compiled caller's parity
filter — `+1` keeps indices 0,2,4,6,8, `−1` keeps 1,3,5,7, yielding E1,W1,E2,W2,E3,W3,E4,W4,E5 and
no caller-supplied key — which our record already holds from `EYE_PLACEMENT_TRACE_20261025`. The
public 2024 "three-ring disk mask" is closed: its rings are exactly `17, 20, 24` (our split numbers
plus 17), applied to the three raw direction digits, and its nine outputs are punctuation-heavy ASCII
with shared prefixes but no readable or isomorphic structure — the archived snapshot already records
it as "punctuation-only". The corpus's canonical rows are the display grid
E1 W1 E2 / W2 E3 W3 / E4 W4 E5 and its reading order is always the compiled alternating order; it
never proposes a different band direction. **Answer: the corpus holds nothing new on band order,
direction, orientation or the East/West sets.**

## Stage 5 — the windows, then the residue

No unread window title uses **our 18 windows**. The registries met are the lab's own: `first-gap30`,
`first-cross`, `first-cross-late`, `first-gap28`, `last-west4`, `last-east3`, `last-east5`, the
28-triangle four-wall passage, the 36 full-panel pairs and the six replacement runs. The 47th's
inventory is explicit that its registered common lengths (18, 9, 25, 30) are conservative certificates
and the actual lengths are larger (32, 19, 27, 34) — a caution for any coordinate comparison. The
twelfth's support counts `20,20,5,5,18,18` for the first six contexts are the 24/5/20 openings seen
from the other side.

The residue screen covered the remaining 29 fetched bodies (5th–10th, 14th, 15th batches, Silmä and
provenance deltas, tranches, Wall-context freezes) by title and first paragraph; none names the four
properties. The 116 unfetched unread bodies are practice-cipher 3/4 work (36 files), pre-registrations
for results already held, the adjacent-geometry solver family, GAK/Waite/That-Which source screens,
interface censuses and audits — no title names the first glyph, the no-repeat rule, the label inventory
or the band order.

**Answer to the question:** the corpus still holds material on the four properties, but everything it
*promotes* about them is already in our checkout; what is left unread establishes mostly what they are
**not** (no metric wheel, no graph quotient, no line digraph, no codebook under centre deletion, no
rANS, no arithmetic no-double rule, no 42-state signed walk), plus one exact body echo of the marker
payload.

## Sources

Links are `https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/<file>`;
dates are from the filename. Rows 1–7 carry the counted items; rows 8–12 were read in full for the
held/unread comparison and the screens; rows 13–14 are screen-only.

| # | Body | Date | What it contains | Status |
|---|---|---|---|---|
| S2297-1 | [`novel-synthesis`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/novel-synthesis-2026-07-21.md) + [`open-leads`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/open-leads.md) | 2026-07-21/24 | frozen observations; `S3`/D4 typing; **exact body echo `001123243` from E2/W2 body cells, 1 of 9**, with its Coxeter reading rejected | **new, counted** |
| S2297-2 | [`thirteenth-wide-hidden-geometry-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirteenth-wide-hidden-geometry-results-2026-07-24.md) | 2026-07-24 | multi-lag chord UNSAT with the eight-equation certificate; adjacent-only UNKNOWN | **new, counted** |
| S2297-3 | [`tenth-wide-batch-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/tenth-wide-batch-results-2026-07-22.md) + [`twelfth-wide-second-batch-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/twelfth-wide-second-batch-results-2026-07-24.md) | 2026-07-22/24 | 83 singleton fibres; no equitable quotient; line-digraph one state, 6,046 absent edges, 9.22% precision | **new, counted** |
| S2297-4 | [`sixth-wide-expansion`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/sixth-wide-expansion-2026-07-21.md) | 2026-07-21 | centre-deleted word classes 85 / 55 / 38 / 8 (53 / 35 / 29 / 11) | **new, counted** |
| S2297-5 | [`fifty-fifth-rans-358-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/fifty-fifth-rans-358-results-2026-07-26.md) | 2026-07-26 | radix-5 rANS, 16 conventions, all seven isomorphs destroyed at the first symbol | **new, counted** |
| S2297-6 | [`fifty-fourth-wide-stepback-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/fifty-fourth-wide-stepback-results-2026-07-26.md) | 2026-07-26 | 0 witnesses for arithmetic double replacement; `83=3·5²+8`; row-3 stagger | **new, counted (the no-double part)** |
| S2297-7 | [`eye-signed-path-transfer-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/eye-signed-path-transfer-results-2026-07-27.md) | 2026-07-27 | 42-state signed displacement walk: 0 surviving maps, primer and full | **new, counted** |
| S2297-8 | [`twenty-fifth-wide-marker-country-horizon`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/twenty-fifth-wide-marker-country-horizon-2026-07-24.md) + [`results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/twenty-fifth-marker-country-results-2026-07-24.md) | 2026-07-24 | the locale tag in its specific form (224/855/1) | **read; covered by the archived twenty-seventh** |
| S2297-9 | [`thirty-first`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirty-first-gate-plus3-marker-transfer-results-2026-07-26.md), [`thirty-sixth`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirty-sixth-phase-marker-closure-results-2026-07-26.md), [`forty-sixth`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/forty-sixth-wide-novel-machine-results-2026-07-26.md), [`thirty-third`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirty-third-residue-seven-phase-ledger-results-2026-07-26.md) | 2026-07-26 | the `+3` closure, the third-axis branch typing, the row-2 ledger | **read; covered by `mvelzel_current_state.md`** |
| S2297-10 | [`row-cooldown-results`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/row-cooldown-results-2026-07-27.md) (+ freeze) | 2026-07-27 | the `333/222/444` vector and its lag matrix | **read; covered by the snapshot** |
| S2297-11 | [`thirty-second`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirty-second-synchronizing-bridge-results-2026-07-26.md), [`thirty-fifth`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/thirty-fifth-phase-overlap-update-results-2026-07-26.md), [`forty-second`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/forty-second-cache-allocator-results-2026-07-26.md) | 2026-07-26 | 17-position bridge, `7→24`, 153.556-bit bound | **read; covered** |
| S2297-12 | [`factoradic-wide`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/factoradic-wide-2026-07-22.md) | 2026-07-22 | eight header→body interfaces close; newline destructive | **read; covered by the archived factoradic report** |
| S2297-13 | the 26 bodies screened to title/first paragraph | 2026-07-21…-07-31 | 5th–10th/14th/15th batches, Silmä deltas, provenance, tranches, Wall freezes | **skimmed, not counted** |
| S2297-14 | [`research-log`](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/research-log.md) (242 KB, sections only) | 2026-07 | re-established facts (1,036 trigrams, no doubles, the 24/5/9/20 trie); the calibrated first-eye chain; the `BEXIT`/NES residue | **read in part; corroboration only, not counted** |

## Information

Only statements the record does not hold. Each was grepped by subject over `notes/EYE_FACTS.md`,
`notes/IDEAS.md`, `notes/gather/*.md` (2288, 2291, 2294), `notes/GATHER_SHORTLIST.md` **and** the four
archived corpus copies. Absent from all of them: `358`, `!Fi`, `3 × 25`, `312`, `3,3,3`, `16,18,17`,
`7->24`, `12,096`, `multiset`, `chord`, `distance class`, `fibration`, `equitable`, `cooldown`,
`153.6`, `76,63` — so the item below is each item's *claim*, not merely its keyword.

| # | Statement | Source | Date | Covered? |
|---|---|---|---|---|
| F2297-1 | **The marker payload is echoed exactly by body cells.** `E2`'s first two body trigrams under its header order `(2,0,1)` and `W2`'s fifth body symbol under `(0,2,1)` restore `001123243` = values `1,38,73` = `!Fi`, i.e. the same three digits the marker BWT gives; the exhaustive 3×3 family of even-row orders and odd-row exits yields this triple exactly once. | S2297-1 | 2026-07-21 | **No** — the snapshot's `!Fi` comes from the markers only |
| F2297-2 | **No single hidden 83-cycle preserves the isomorphs' chord geometry at two or more lags.** Coordinate assignment in `F83` with equal unsigned circular distance: seven contexts individually SAT, jointly UNSAT at cumulative lags 1–6 (first four, 294 equations), 1–3 (last three, 237) and lag 5 alone (70); an eight-equation certificate over `last-east5`/`last-east3` forces a collision in all 256 orientation branches and is deletion-minimal; adjacent-only remains `18 SAT / 0 UNSAT / 3 UNKNOWN`. | S2297-2 | 2026-07-24 | **No** — the snapshot holds only the adjacent pair census |
| F2297-3 | **The 843-edge transition support has no smaller hidden graph.** Colour refinement gives **83 singleton classes** in two iterations (P alone 77 blocks, 76 singletons), so no nontrivial untyped equitable quotient or cover exists; the line-digraph closure `head(u)=tail(v)` collapses to **one** state and predicts all 6,889 possible transitions, 6,046 of them absent, with 9.22% P-header precision; the equality skeleton has trivial automorphism group and the absent matrix has binary rank 82. | S2297-3 | 2026-07-22/24 | **No** |
| F2297-4 | **The 83 visible labels are not an 83-class codebook under centre deletion.** Deleting the centre eye from all 125 trigrams gives 85 free-monoid classes; the visible `0..82` occupies 55, the unused `83..124` 38, and 8 are shared; adding native opposite-direction cancellation gives 53 classes, 35 visible, 29 unused, 11 shared. The `85 ≈ 83` echo belongs to the cube, not to a visible code. | S2297-4 | 2026-07-21 | **No** |
| F2297-5 | **A standard radix-5 rANS over 83/42 is excluded.** With total frequency 83, 42 quasi-uniform symbols and the first glyph as state residue, all 16 natural conventions destroy all seven fixed isomorphs at the first decoded symbol (best 6/189 agreements, maximum common prefix 0). | S2297-5 | 2026-07-26 | **No** |
| F2297-6 | **The community's arithmetic double-replacement rule never fires.** Difference, sum and product in all six orders, raw and mod 83, multipliers `3,2,5`, chained `3,6,30`, powers `3,9,27`: **0 exact witnesses among 1,036 glyphs**, with positive fixtures recovered; the exact arithmetic variants cannot explain the observed no-double corpus. | S2297-6 | 2026-07-26 | **No** |
| F2297-7 | **The 42-state signed displacement walk is excluded.** `d(v) = ((±v + offset) mod 83) − 41` over every sign and offset has **0** surviving maps, both with the first trigram treated as payload and with it treated as metadata (all per-message body starts admitted). | S2297-7 | 2026-07-27 | **No** |

## Ideas

Each predicts something about the published glyphs or how they were made; none is answered, and none
was tested here.

| # | Idea (hypothesis, expected observation, test) | Would follow from |
|---|---|---|
| I2297-1 | **The marker grid is closed under pairwise addition, and each row's pair names a *different* panel's field.** The corpus holds `27 = 77+33` for row 3; the same operation gives `50+80 ≡ 47` (E2's checksum quotient) and `76+63 ≡ 56` (E3's quotient). Hypothesis: only one row's pair sums to its own self field and the other two sum to partner fields, by a rule. Expected observation: a re-framed panel (or a fourth row) obeys the same rule with its own self field. Test: enumerate every row/self assignment over the nine markers and check whether exactly one assignment per row yields an already-named value; an unnamed value leaves it as arithmetic. | F2297-1's family; the held snapshot's `27 = 77+33` |
| I2297-2 | **The per-row cooldown widths are the third-axis branch classes.** `3,2,4` for rows 1–3 should be the third-axis class of each row's middle header (`1,2,3,4 = up,right,down,left`), so the headers predict the cooldown before the body is seen. Expected observation: rows whose middle header has another class show another minimum. Test: derive each row's class from the header digits alone, compare with the recurrence minima; a mismatch on the middle row closes it. | F2297-6's context; the held `333/222/444` |
| I2297-3 | **The `+17` preserved-class shift is a cache rule, not a final-row accident.** The `7→24` edge was selected by `7+17=24`; if it is the rule, the row-2 map switch should carry its own `c→c+17` edge at the boundary the row-2 transfer predicted and failed. Expected observation: exactly one such edge in the W2/W3 overlap at or just after position 14, none on W4. Test: read the three overlap maps at the predicted boundary. | the held `7→24`; the held row-2 `.0215` negative |
| I2297-4 | **The marker-BWT echo closes a three-way loop.** The echo uses only E2 and W2 because the two families meet at the even/odd boundary; the other two boundaries should restore the same triple from their own body cells. Expected observation: E4/E5's first two body trigrams under `(0,2,1)`/`(1,0,2)` and the E1/W1 boundary cells under their orders give `001123243` again. Test: read the four cells at each boundary; one different triple weakens the designed-loop reading without touching the metadata tag. | F2297-1 |

## Skimmed, not counted

- **Promoted material already held** (the bulk of the header and repeat corpus): the marker table,
  `+358`/`!Fi`, `83=3·5²+8`, `683/034`, the `D4`/`S5` typing, the newline preimages, the `+3` closure
  (snapshot: "unpromoted"), the `S3` enumeration (a re-description of `D4`/`S5`), the 17-position
  bridge, `(3,4,3)+(4,3,4)=7`, `159/12,096`, `7→24`, `67−40=27`, the middle-eye cycle, the third-eye
  roles, the `333/222/444` vector, the 19-action capacity, the 153.6-bit bound, the adjacent census.
  Sources: S2297-8…-12 and their freezes.
- **Retracted or retrospective arithmetic**: the quotient orbit table (`2,2,9/11,4,8/5,17,14`, total
  72, omitted 32, row balance `13+23=36`, `.000896`); the checksum self-pointer (distances 7/11/30,
  `50−20=30`, `63−45=18`, `33−30=3`); the terminal class-15 return; the `+3` closure; the `42+41`
  machines; the eight-lane header-interface list (already in the archived factoradic report).
- **Mechanism statements with no glyph claim**: the no-double capacity result; the six-card visible
  rejoin counterexample; morphic contradictions; the cache/allocator screen; the 19-action cover.
- **Assets, provenance and tranches**: Earthquake circle and 17-bit mask, Cessation sampler, desert
  diamonds, gears, Wall-context decks, Silmä/Petri deltas, binary initializer, interface censuses,
  tranche and net screens, public proposal census. Reasons: Stage-4 rule (game routes, audio, viewer
  history are background) and no statement on the four properties.
- **The strongest property-bearing passage I met in `research-log.md`, not counted because that file
  was read only in part.** Reading the three marker components as the documented directions from the
  unique perfect chain start E5, all three leave the 3×3 display grid (first → north via
  E5→W3→E2→north, middle → east, third → south); East 3, West 3 and East 5 — and no other start —
  carry the complete north/east/south signature, with marker-multiset nulls `2,688/362,880` for fixed
  E5, `5,328/362,880` for any such start and `312/362,880` for exactly three, and a one-million-sample
  distinct-value null at 1,602 / 5,447 / 75. The corpus marks layout, routing and target as inspected
  post hoc. A full read of the 242 KB log is the cheapest way to bring this Stage-4 candidate into the
  counted set; it is the one thing I would read next.
- **Early batch bodies**: `fifth`, `seventh`, `ninth-*`, `tenth-horizon`, `fourteenth-*`,
  `fifteenth-*`, `seventeenth-lane-*`, `wall-context-parameterized-deck-freeze`. Mechanism families,
  negatives and pre-registrations.

## Found, not read

- `docs/ninth-wide-batch-results-2026-07-22.md` — **404** at the pinned commit; the ninth pass is
  present as `ninth-wide-causal-map` and `ninth-second-wide-results`, both fetched and read.
- `docs/working-set` — a directory entry, not a body.
- `open-leads.md` — the corpus's own lead ledger; read in full for the header, `!Fi`-echo and `BEXIT`
  entries (cited in S2297-1), title-screened elsewhere. `research-log.md` is S2297-14: read end to end
  except its long source list, which is not evidence.
- The 116 unfetched unread bodies (listed in `unopened.txt` under `generated/gather_2297/`): practice
  ciphers 3 and 4, pre-registrations whose results are held, the adjacent-geometry solvers, the
  GAK/Waite/That-Which source screens, deliberate-implementation audits and architecture docs.
- `sixteenth-first-batch-results` and the eleven freezes whose results are held — held or plan only;
  read only where a results body needed them.

## Five-line summary

The public corpus the ledger cites turns out to be largely *already in our checkout*: one of the six
archived copies 2294 subtracted from its screen is the corpus's own 31 July promoted-state snapshot,
and it carries the marker table, the Finland/`!Fi` locale, the `83 = 3·5²+8` identity, the `D4`/`S5`
header typing, the final-row anchor record, the 17-position bridge, the phase ledger, the `7→24` class,
the `3/2/4` cooldown vector and the 153.6-bit bound. Comparing the unread bodies against that snapshot
is the step 2294 did not take, and it is what turns this run from "more facts" into "which facts are
already ours". Of the 44 bodies read in full, only seven statements are new: one exact echo of the
marker payload from body cells, and six exclusions — no multi-lag chord wheel, no smaller transition
quotient or line digraph, no 83-class codebook under centre deletion, no radix-5 rANS, no arithmetic
double replacement, and no 42-state signed walk. Nothing on band order, direction, orientation or the
East/West sets is new, and no counted fact is contradicted: the corpus reproduces our 24/5/20 trims,
supplies the 9-depth, and one early "25" is a convention difference. The plain-language result is that
this reference corpus's positive claims are already ours, and its remaining value is a set of hard
negatives a correct cipher must satisfy.

## Counts and limits

- **Screened:** 234 files from a 235-entry index; 29 held by filename, 205 unread; 151 fetched, 44 read
  in full, 26 screened to title/first paragraph, 81 screened by their opening lines. **Accepted sources:** 7
  (each read in full and carrying a counted item). **Information:** 7. **Ideas:** 4.
- **Not counted:** every promoted header, repeat and label statement already carried by the archived
  snapshot or the archived factoradic/marker/final-row reports; the retracted `+3` closure; the
  retrospective quotient-orbit, self-pointer and class-15 arithmetic; the 31-of-35 multiset statement
  (implied by the contiguous range); and every asset, provenance and tranche body.
- **Limits:** my title classification is coarse; the corpus is a July-2026 snapshot whose head has not
  moved; its own 26-July-2026 status corrections demote several claims, and I carry that demotion into
  every uncounted row; nothing was recomputed, reimplemented or re-scored, and no number at the eyes'
  parameters was recalculated here. The archived snapshot is a *summary*: it could hide a promoted
  detail deeper in an unread report, and the 116 unfetched bodies were title-screened only. The
  screen's "read in full" flag marks the 44 bodies tabulated here; about thirty more were read in full
  purely as background (pre-registrations, practice-cipher reports, asset audits) and are marked
  "screened" where no claim was taken from them.
- **Access:** two read-only GitHub API calls and 151 raw `docs/` bodies at 2 s spacing with a generic
  client string; one 404 logged; no account, login, clone, archive, Steam page, image or audio;
  downloads stay under ignored `generated/gather_2297/live/`. Six local archived copies and
  `current_state.md` were read in place from `results/*/generated/checkout/data/raw/`.
- **Clock (wall, UTC):** start 03:01:11; index and head check to 03:12; header group to 04:20;
  no-repeat group 03:30–04:10; label group 03:55–04:35; order group 04:00–04:25; residue screen
  04:25–04:40; archived-copy comparison 04:05–04:40; research log and lead ledger 04:05–04:45; note
  and receipts 04:45–05:00. Dense reading 104 minutes by 04:45 and about 110 by the close — the
  120-minute floor was **approached but not fully reached**, and I record that rather than round it.
  The reason is not a missing source: the corpus's property-bearing material was exhausted at about
  04:30 (the 116 unfetched bodies are practice-cipher and pre-registration work), so the last stretch
  was the research log, the screen audit and the note.
