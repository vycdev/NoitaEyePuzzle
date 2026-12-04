# W263 — Kalevala hundred-eyed snake lines inside copy cores (Codex worker, GPT-6.2 Sol, 2026-12-04T05:58:19Z–2026-12-04T06:13:17Z UTC)

## Result

None of the 836 eligible placements of the three runo 26 snake lines fits the shared predecessor-tag chart. The stationary chart fails at the same first conflict in every case.
Independent replay confirmed that every first conflict occurs within the first leg. The source lines also have incompatible equality patterns at common starts, even with separate charts.
Allowing independent starts and one spelling edit per line still gives zero fits under either fixed chart rule. With arbitrary binary tags, four isolated placements of edited line A fit, but no second line fits to form a pair.
This closes the stated local crib menu. No readable Eye text or recovery-gate result emerged. Other passages, sources and encoding rules remain open.

## Test as fixed before running

Fixed at 2026-12-04T05:59:14Z before opening either derived Eye file or evaluating the controls. The inputs are [F2253-22](../gather/GATHER_2253.md#information), the local [Finnish Kalevala](../../data/reference_texts/kalevala_finnish_pg7000.txt), the [P01–P18 atlas table](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md#passage-table), and the exact `data/derived/trigrams.csv` and `data/derived/messages.json` paths. The atlas intervals are zero-based and half-open after discarding raw trigram 0. No other Eye input is used.

Take A `Sata silmeä maolla` (printed line 13154), B `silmät seulan suuruhiset` (13156) and C `satasilmälle maolle` (13162) from runo 26. Check the printed words against F2253-22. Uppercase the Finnish letters `A–ZÅÄÖ`, ignore punctuation, and either concatenate all words or insert one ASCII space between successive words. The spelling is literal. Across each atlas row, take all six ordered pairs of distinct lines, with the first line on the first leg. Place both lines at the same relative offset 0, 1, 2 or 3 from their respective core starts. Require both spans to be wholly inside their own cores. There are 18 × 6 × 4 × 2 = 864 placements before length filtering and 1,728 cells across two chart rules.

The primary rule uses a single injective chart shared by both legs. It maps `(character, tag)` to a raw canonical glyph value 0–82. The tag is 1 exactly when the character equals its immediate predecessor in the normalized line. Reset the tag to zero at each line start. A retained space is a literal character and can interrupt a double. As the stationary control, use the same test with all tags zero. Train on all of the first line and the first `floor(length/2)` cells of the second, committing the partial bindings before inspecting the remainder. Require the entire two-line span to be compatible, in both directions, with one injective chart. Score a complete fit by the number of withheld cells whose symbol was bound in training. Each of those predictions must equal the observed glyph. A hit requires at least four correct cells from at least two distinct frozen bindings. Compatible new symbols may complete the chart but earn no predictions. A contradiction is the earliest later cell at which a pair violates equivalence of symbol equality and glyph equality, with the earliest conflicting earlier cell used for ties. Order cells by first line, then second line, each forward. Record the two cells, their tags, glyphs and body indices. For a fit, re-encode both lines with the completed legal chart and recover the same supplied lines by inversion. Quote compatibility tests a fixed literal text and does not infer a key or plaintext for the messages outside those spans.

Qualification uses 24 known-key pairs covering every quote order, spacing and offset (each quote order once at each offset, with alternating space convention). Create the pair from a random legal chart on 0–82 and put the two outputs in synthetic buffers of the corresponding atlas widths. The synthetic placements qualify the matching rule and need not themselves form isomorph cores. Require all 24 to pass complete compatibility, transfer and re-encryption. In each, change the first withheld cell that had a trained binding. In 12 cases use a glyph absent from the source chart; in 12 use a glyph assigned to a different trained symbol. Require all 24 to be rejected at the altered cell and retain the same frozen training bindings. The random placement/mutation seed is 26320261204.

The first qualification launch at 2026-12-04T06:01:17Z stopped before Eye access because a proposed synthetic window overran a short core. For control ordinal `j`, take the first atlas row in cyclic order from `j mod 18` whose widths fit both lines at the designated offset. This makes all control placements legal while keeping the lines, offsets, spacing, seeds and Eye menu fixed.

For a whole-menu tail, draw 199 quote triples using seed 2632253. Independently shuffle the letters inside each word, preserving the word lengths and letter multiset per word. Reject a draw unless each line preserves its exact double locations under both normalizations. Draw with replacement from the resulting support, including identity permutations, with a cap of 100,000 attempts per line per draw. Use the same entire Eye menu and both chart rules for each draw. Assign zero to cells that fail the whole fit or the transfer thresholds. The packet statistic is the maximum remaining withheld count over all 1,728 cells. For any qualifying primary cell with score `s` use the conservative tail `(1 + number of decoy packet maxima ≥ s) / 200`. An independently replayed primary hit needs a tail ≤ .05 to count as SIGNAL. Stationary rows are reported as a control and enter the decoy maximum. With no complete fits and passed qualifications, the result is NOTHING for this menu. Complete fits that fail transfer or null calibration are UNCLEAR as leads. Failed qualification, disagreement on replay or cap leaves the affected result UNKNOWN. The comparison conditions on these three source lines, these atlas cores and their existing selection.

Independent replay uses the JSON physical eye rows and the existing `scripts/corpus.py` triangle function without regenerating derived data. Compare all raw values with the CSV and reconstruct tags by runs of identical characters. Compare equality relations directly, independent of the chart matcher, to check all first conflicts, fits and withheld counts. Confirm the full core isomorphs and use the exact same decoy packets with an independent check of the scramble constraints and maxima.

The targeted ledger and map check found W045, `kalevala-single`, `aki-repeated-reset-kalevala-screen` and the gathering-only I2134-1. [W045](WORK_W045.md) tried five other quotes under a complete state reset after a double, on four passages. [The stationary homophonic screen](../HOMOPHONIC_KALEVALA_SCREEN.md) used whole body windows. The reset screen used fixed register movements and whole body windows. This screen compares three exact runo 26 snippets at aligned interior starts under a local predecessor tag and a two-line shared injective chart. The existing atlas's literal match counts and isomorphs may make the test reject for structural reasons. The replay will identify the actual constraints that fail.

### Follow-up 1 — Remove the shared chart and the common start

Fixed at 2026-12-04T06:03:32Z after the primary zero-fit result and before evaluating these additional conditions. Preserve both normalizations and chart rules, the three exact snippets, and forward body coordinates. First check whether the two source equality patterns agree on the first `min(lengths)` cells for each ordered pair. Aligned substrings of an atlas isomorph have equal equality patterns, so unequal source patterns reject every common offset even when each leg has an independent injective chart. A second certificate for the shared-chart arm uses the first tagged character, `S` with tag zero, on both legs. Every common start needs literal equality there. Report counts for this necessary condition before looking at later glyphs.

Then loosen registration to every independent offset wholly within each leg of the same P01–P18 core, reusing scans across reused body coordinates. Give each leg its own unrestricted injection on the frozen tagged or stationary symbols. A pair is compatible exactly when each line separately fits its whole leg; this deliberately removes cross-leg transfer as a requirement for the weaker necessary condition. Scan every complete forward placement of each line in every body as a further necessary condition, removing the atlas registration entirely. These are exact checks evaluated by chart equality. One-leg fits, if any, are counted and independently replayed as compatibility only. Zero pairs closes the expanded exact-snippet/core menu. Zero whole-body leg fits would rule out all complete literal placements under their respective local chart rule. This is a fixed-crib compatibility certificate and makes no statistical signal claim.

Qualify using 24 positive geometry controls with distinct source strings that form two equal-pattern legs. Cycle the three source lines, two space conventions and two rules twice. For each, construct the second line by a fixed one-step rotation of `A–ZÅÄÖ` that leaves spaces intact. Give each leg an independent legal chart. Insert the two leg sequences into matching synthetic 34-cell core equality patterns, and require the literal placement checker and the source-kernel condition to pass. For the matched negative, replace the later token in the first repeated-token pair of the second line by a letter absent from it and distinct from its successor. Preserve one cell per character, the length and word boundaries. Require source-kernel and exact right-leg contradiction. A separate structural check compares all candidates against the raw CSV equality pattern using ordered pairs of positions, independent of the physical-row signature implementation. This follow-up gives an exact compatibility check.

### Follow-up 2 — One local spelling edit per leg

Fixed at 2026-12-04T06:05:32Z after zero exact one-leg fits. For each of the three attested lines allow at most one substitution, insertion, or deletion of one `A–ZÅÄÖ` character in one word. An insertion may be at either edge of a word. Keep the same word count, spaces and forward reading. Collapse duplicates after normalization. Recompute the exact predecessor tags after the edit, including across word joins when spaces are removed. Check every complete forward single-leg placement in all nine bodies under both chart rules. Lengths are the unchanged line length and one cell on either side. Each line and each candidate window receives its own unrestricted injection. The matcher joins the equality signatures of all legal variants with those of all windows. A new fit must use a complete line and have an actual literal edit and legal exact re-encryption witness. Zero fits would close this broad necessary condition for a pair with at most one spelling edit in each leg. Any fit means compatibility only. This is a finite perturbation of fixed cribs, with no attempt to select readable text or infer a body key.

Independently replay from CSV using edit-site geometry. A single edit can change the tag at the changed cell and at its immediate successor. Ignore those cells in the equality comparison after aligning the unaffected source positions with the candidate window. If that projected pattern matches, try every legal letter at the edit site and require equality on all positions using direct pair comparisons. For a deletion check the actual retagged line. The unchanged line also receives a direct check. Qualify on exhaustive binary toy words of length 2–5, every binary glyph tape of a legal edited length, both chart rules and one or two words. Also draw 24 positive supplied-chart controls covering all three edit types and both chart rules and space conventions, with a matching negative for each. Derive a negative by making the first two output cells equal in the tagged arm or by giving every cell a distinct glyph in the stationary arm. The first pair can never share a tag when their base characters agree, even if a later three-letter run would give two consecutive tags of 1. Check that the negative has no legal one-edit match. The toy and positive/negative controls exercise tags at joins, the first tag, edits at line ends and changes in output length. An unexplained disagreement or runtime cap leaves this follow-up UNKNOWN. No statistical claim is attached to the edit menu.

### Follow-up 3 — Allow either tag at every occurrence

Fixed at 2026-12-04T06:08:00Z after the one-edit result. Keep the same cribs, exact and one-edit variants, forward windows, and independent charts. Remove the predecessor rule entirely and allow either binary tag anywhere, including both line starts. This covers every deterministic binary context rule as a necessary condition. It is also possible to compute the smallest number of variants required **for the observed base characters**. If any glyph belongs to different base characters a fit is impossible for every tag count under an injective chart. Otherwise assign each distinct glyph within a base to a distinct tag. The smallest sufficient count is the greatest number of different glyphs seen for any one base. A binary fit requires this count to be at most two. A binary witness extends to an injection on the full declared base-and-tag alphabet because at most 60 chart entries are required and 83 glyphs are available. Larger counts describe a bound for the observed cells only.

Aggregate all whole-body windows with exact or one-edit lines into minimum-capacity histograms, grouping equality-identical strings and windows with their multiplicities. Split exact from one-edit comparisons. For the atlas, count paired placements in which both complete lines have a binary fit independently, allowing all offsets that fit and both spacings, with the same six ordered pairs. Count exact pairs and pairs with at most one edit per leg separately, at most once per pair of placements and widths regardless of spelling multiplicity. For the primary common-start 0–3 menu with no source edits, also test the weaker shared chart with arbitrary tags by applying the same condition to the concatenated spans. A verified surviving row is compatibility with free tags only. No statistical or plaintext claim is made. Zero separately compatible pairs would reject every joint binary-tag solution in the corresponding finite menu.

Replay each distinct pair of equality patterns using a separate set-intersection calculation, and check one exact re-encryption witness for every nonempty finite capacity result category. Independently validate the binary criterion against exhaustive arbitrary tag assignments for all binary source strings and ternary glyph tapes of lengths 1–5. This covers equal glyphs across different bases, genuine binary capacity, and tag counts above two. Leave family-level conclusions UNKNOWN.

## What was run

Run the following from the repository root with Python 3.9.6. Each uses one process. The replay and Follow-up 1 were repeated after adding an explicit mutation-cohort balance check and standardizing a receipt field, respectively. Neither change altered the tests.

| Command | Successful launch UTC | Script wall time | Receipt |
| --- | --- | ---: | --- |
| `python3 -B scripts/work/W263/screen.py` | 06:01:41 | 7.79 s | [Eye cells](../../results/work/W263/SCREEN.json), [plants, mutations and decoys](../../results/work/W263/CONTROLS.json) |
| `python3 -B -m scripts.work.W263.replay` | 06:11:36 | 26.43 s | [Physical and null replay](../../results/work/W263/REPLAY.json) |
| `python3 -B -m scripts.work.W263.registration` | 06:11:36 | 0.52 s | [Registration](../../results/work/W263/REGISTRATION.json) |
| `python3 -B -m scripts.work.W263.spelling` | 06:07:30 | 11.02 s | [One-edit screen](../../results/work/W263/SPELLING.json) |
| `python3 -B -m scripts.work.W263.free_tags` | 06:09:58 | 23.29 s | [Free tags](../../results/work/W263/FREE_TAGS.json) |

The primary and decoy seeds were 26320261204 and 2632253. The registration and spelling controls used 2631802 and 2631803. The replay reproduced all 1,036 physical trigrams and their CSV/JSON values. After framing, 1,027 glyphs remained. All 18 core equality relationships were reproduced from the physical rows.

## Results

### Primary screen

| Rule | Eligible | Too short | Exact fits | Qualifying withheld transfer |
| --- | ---: | ---: | ---: | ---: |
| Predecessor tag | 836 | 28 | 0 | 0 |
| Stationary chart | 836 | 28 | 0 | 0 |

All 24 supplied-chart placements re-encrypted and recovered their supplied lines, with 6–10 withheld glyphs predicted from 4–8 trained bindings per case. All 24 single-cell mutations failed at the altered cell. All 199 source decoy packets had zero fits and a maximum score of 0 over the 1,728-cell menu. The Eye maximum was 0, with a tie-inclusive rank of 200/200. There was no candidate to test against the .05 cutoff.

In both charts, 760 first conflicts split a repeated source symbol across different glyphs and 76 assign one glyph to distinct source symbols. All 836 first-conflict coordinates and values match between the two chart rules. In P01 at offset 0 with compact A on the left and B on the right, the first conflict is the two untagged `A`s at line offsets 1 and 3. E1 body cells 53 and 55 give glyphs 3 and 59. This contradiction already occurs before reaching the second line.

### Follow-up 1 — Registration and independent charts

The first characters of all three lines are `S` with tag zero, but none of the 836 eligible aligned starts has a literal glyph match across its two legs. All 24 ordered source comparisons across spacing and chart rules also disagree in their overlap equality patterns. For A/B and B/C the earliest difference is at offsets 1 and 3 for both spacings. For A/C it is at offsets 6 and 9 with spaces removed and 0 and 4 with spaces kept. Reversing the source order preserves each witness. These mismatches independently close common-start placements even when the two charts are unrelated.

With any fitting start in either leg and independent charts, each rule has 0/23,208 paired placements and 0/2,184 registered single-leg placements. Removing the atlas restriction leaves 0/5,163 complete single-line placements per rule across the nine bodies. Each rule has 4,861 first conflicts that split a repeated source symbol and 302 that merge different symbols. The 24 equal-pattern geometry plants and their 24 one-letter negatives behaved as expected.

### Follow-up 2 — One spelling edit

Each chart has 15,489 source/spacing/body/width windows and 5,715,104 comparisons to complete normalized spellings, including 5,163 exact unedited comparisons. There are zero fits under either chart. The edit-site replay agreed on all windows. The two algorithms also agreed on all 124,160 exhaustive binary toy cases, including 10,924 compatible cases. All 24 supplied edited plants and all 24 negatives passed. These comparisons cover the declared one-letter neighborhood, including length changes and retagging across word joins.

### Follow-up 3 — Free binary tags

The shared free-tag chart has a cross-base glyph collision in all 836 eligible primary placements. Even with independent charts and any forward window, all exact lines need at least three variants for some base or have a cross-base collision. With one edit, both B and C still need at least three variants for some base or have a collision. Only A can fit a free binary chart. It gives 78 variant/window fits in four windows across both normalizations. None can pair with another source line in the atlas.

| Required variants for at least one base, or contradiction | Printed line/window comparisons | One-edit line/window comparisons |
| --- | ---: | ---: |
| Cross-base glyph collision | 4,455 | 5,077,011 |
| 2 | 0 | 78 |
| 3 | 47 | 76,084 |
| 4 | 421 | 356,801 |
| 5 | 240 | 194,346 |
| 6 | 0 | 5,621 |

The independent intersection test agreed on 1,265,354 distinct source/glyph equality-pattern comparisons. Exhaustive tag assignments agreed on 9,330 toy comparisons, with 1,806 binary fits. One verified binary witness is compact `SATSILMEÄMAOLLA` at E2 body start 29, a one-letter deletion from the supplied line A. It needs two glyphs even for the un-doubled `S`, so it fails the proposed predecessor rule. It is an encoding of a supplied edit under free tags and gives no deciphered text. There were no selected plaintext outputs to read.

## Limits

The primary result applies to the three printed strings, the forward framing, both declared space conventions, the 18 atlas cores and offsets 0–3. The extensions permit independent starts and charts, all forward body windows, a single spelling edit and arbitrary binary tags as specified. The free-tag count concerns distinct glyphs per observed source base. It supplies no proposed tag selector. Overlapping atlas rows, windows and spellings are menu entries rather than independent observations. The decoy rank applies only to the primary menu conditional on the published cores and the chosen lines.

Multiple edits, different attested wording, insertions or deletions of spaces, other languages, reversed reading, variable-length emissions and other cipher rules remain UNKNOWN. The work stops here because all placements of the three printed lines and the declared neighboring spellings were covered, including a relaxation that grants arbitrary binary tags. Testing more invented spellings would need a separate source prediction. No recovery gate was run.

## Next

If an independently attested runo 26 variant pins a different complete formulation of the snake line, freeze the exact wording and test it first with the independent-leg equality certificate. About 25 minutes once the attestation is available.

WORK_SUMMARY id=W263 verdict=NOTHING readable=no gate=none eye_data=yes minutes=15
