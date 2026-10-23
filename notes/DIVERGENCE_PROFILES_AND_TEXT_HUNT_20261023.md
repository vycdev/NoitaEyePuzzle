# Divergence profiles and local text hunt, October 23, 2026

**The rejoins favour mechanisms that preserve much of the correspondence after
an edit, but do not identify one of the four broad classes.** Four-symbol memory
explains E1/W1's early blocks with just two single-letter edits eight positions
apart. E4/E5 defeats a *non-cancelling disturbance-window* interpretation of
that explanation. Overlapping edits can cancel, however: a fixed sum-window
construction reproduces both binary masks at every tested width. Shared-class
shuffles, sparse deck discrepancies and plaintext-independent position maps
remain structurally possible. Random thoroughly mixing deck controls are strained.

**No credible plaintext set was found. No tested E1/W1 source pair matches the
primary one-character mask.**
There are many formal prefix-tree matches among arbitrary corpus excerpts and
under the half-character heuristic; those are counted, not passed off as a
solution. The detailed mismatch mask is substantially more selective.

## Scope, framing and receipts

The owner/orchestrator's bounded Tier 1 task began at **11:35:32 UTC**, with a
**14:35:32 UTC** cap. It finished before that cap; this is not a claim that three
hours elapsed. One worker used this checkout. The [scope](../results/divergence_text_hunt_20261023/SCOPE.json)
declares inputs and ownership. The existing idea ledger, shared-class audit,
deck-discrepancy proof, lag sensitivity and prior game-text screens were checked
before the new comparisons. No sub-agent, game execution, Steam login, download,
external post, unknown-key fit or original-key recovery/gate credit occurred.

All nine messages are previously exposed. The input is exactly
`data/derived/messages.json`, `values`, with each first marker removed.
**Index 0 below is original c1**, and every interval is zero-based, half-open.
The fifteen positions conventionally called the header remain included. Common
body reset, current-letter injective readout and character alignment are model
assumptions, not discoveries about those headers. No ninth-message holdout is
claimed. The original exact-key gate is unchanged.

The [script](../scripts/divergence_text_hunt.py), [profiles](../results/divergence_text_hunt_20261023/PROFILES.json),
[simulations](../results/divergence_text_hunt_20261023/SIMULATIONS.json),
[source extraction](../results/divergence_text_hunt_20261023/EXTRACTION.json),
[search](../results/divergence_text_hunt_20261023/TEXT_SEARCH.json) and
[file manifest](../results/divergence_text_hunt_20261023/MANIFEST.json) are the
compact receipts. Extracted game/reference text, source-file inventories and
bulk candidates remain in ignored `results/divergence_text_hunt_20261023/generated/`.

## 1. Verified geometry and complete masks

All the orchestrator's opening claims reproduce exactly. The nested forks are:

| Group | Common prefix length | Children differ at that index |
| --- | ---: | --- |
| All nine | 2 | E1/W1/E2 versus the other six |
| E1/W1/E2 | 24 | Three different next symbols |
| W2/E3/W3/E4/W4/E5 | 5 | W2, W3, and E3/E4/W4/E5 |
| E3/E4/W4/E5 | 9 | E3 versus E4/W4/E5 |
| E4/W4/E5 | 20 | Three different next symbols |

The receipt records **all 36 pairwise full equality masks**, the complete mask
after first divergence, and all equal/different runs through the shorter
message. `1` means equal; no position is omitted or repaired. For the six pairs
sharing the two longest openings, the later equal spans are:

| Pair | First divergence | Equal intervals after divergence |
| --- | ---: | --- |
| E1/W1 | 24 | [28,32), **[36,49)**, [54,55), [85,86), [96,97) |
| E1/E2 | 24 | [45,46), [48,49), [80,81) |
| W1/E2 | 24 | [45,46), [48,49), [81,82) |
| E4/W4 | 20 | [23,24), [62,63) |
| E4/E5 | 20 | [24,27), [28,31), [34,35), [37,40), [41,42) |
| W4/E5 | 20 | [21,22), [54,55), [57,58), [63,64), [71,72), [110,111) |

E1/W1 has **20 matches in 74 positions** after divergence; 17 are in its first
25-position window. E4/E5 has **11/93**, all before index 42. The shorter E1/W1
length is 98; E4/E5 is 113. The four-different/four-equal/four-different/thirteen-equal
description is exact. E4/E5's isolated mismatches at **27** and **40** are also exact.

## 2. What the mechanisms do and do not predict

### Position stream, with repeat-skipping variants

For an injective position map `c[t]=f[t](p[t])`, common key/reset gives
`c_left[t]=c_right[t]` **if and only if** the two plaintext units agree there.
Thus E1/W1 requires changes at all eight positions **24..27 and 32..35** before
49, and equality everywhere else in that early span. Two different four-letter
words separated by four unchanged characters are one interpretation; word
boundaries are not known. E4/E5 requires **11** changed units before 42. These
requirements are compatible with the masks; no actual source text is implied.
E1/W1's remaining continuation requires 46 further differences, for 54/98 total.
Under an independent, identical-distribution plaintext model, pair agreement is
at least 1/A for an A-letter alphabet. Its late 2,531 comparisons would expect
at least 93.74 matches for EN27 or 84.37 for FI30, versus 35 observed. That
extra stationary-language assumption is strained; it is not established for
these selected message tails and cannot exclude the position-stream family.

Plaintext-independent masks alone do not guarantee no adjacent repeats. The
earlier [Solitaire/affine audit](SOLITAIRE83_AND_AFFINE_AUDIT_20261023.md) already
retains the relevant independent-mask qualification; it is not regraded here.

Two explicitly simulated no-double variants show why “repeat skipping” needs
a definition. A fixed-position rank among all labels except the previous output
can briefly change later outputs, then rejoin. Rejecting a repeated output and
consuming another stream element can change the branch's stream cursor for the
rest of the message. The rank rule has a unique inverse given the previous
output; a unique decoder has not been established for the cursor-rejection
example. These are public encoder controls, not unknown-key fits, and neither
obeys the simple equality equivalence after divergence.

### Finite memory: distinguish support unions from cancellations

Let `d[t]` indicate a plaintext substitution. A **non-cancelling** width-w
model predicts a different output precisely when
`d[t] OR ... OR d[t-w+1]` is true. It is this stronger model, not finite memory
in general, that implies mismatch intervals must be unions of width-w intervals.
The exact dynamic program minimizes covered equal-output sites, then substitutions.

| w | E1/W1 minimum early substitutions with no exceptions | E4/E5 minimum early coincidental equal outputs | Minimum joint coincidental equal outputs, full compared lengths |
| --- | ---: | ---: | ---: |
| 2 | 4, e.g. 24,26,32,34 | 2 | 2 |
| 3 | 4, e.g. 24,25,32,33 | 4 | 4 |
| 4 | **2: 24 and 32** | **5** | **5** |
| 5 | No exact union; at least 2 equal-output exceptions | 5 | 7 |
| 6 | No exact union; at least 4 equal-output exceptions | 5 | 10 |

“Early” ends at 49 for E1/W1 and 42 for E4/E5. Width six needs five exceptions for full E1/W1,
versus four for its early span. The strict union-of-windows
model at **every w=2..6 is excluded jointly**. A random 83-way window fingerprint
can collide instead; five prespecified independent collisions would contribute
`83^-5`, but that is **not** a calibrated family likelihood: edits, hash contexts
and this diagnostic were selected using the observations. The receipt retains
the exact minimizing positions, not an invented significance claim.

There is a decisive qualification. In

```
c[t] = k[t] + p[t] + ... + p[t-w+1]  (mod 83),
```

a single edit changes exactly w outputs, but a `+1,-1` pair of input differences
can cancel inside their overlap. The abstract differences are realizable by two
binary plaintext streams. With that **fixed public rule**, both complete masks
are constructible at every w=2..6; at w=4 their minimum nonzero binary input
differences are **16 and 26**. Before 49/42 the counts are **2 and 8**. This uses
only equality masks, not numeric Eye differences or inferred letters/keys. It
does not assert that the actual 83 labels, no-double property or natural language
fit this construction. It prevents an invalid exclusion of broad finite memory.

### Shared-class shuffles

The literal [class model](CLASS_XGAK_EVALUATION_20261023.md) reads a distinct
position for each letter and then applies the letter's class shuffle. Changing
one letter to another in the same class changes one output and leaves the next
deck identical. Multiple aligned class-preserving substitutions give exactly
the plaintext equality mask. Thus the eight E1/W1 changes could be two
class-pattern-preserving four-character replacements; E4/E5's isolated changes
are allowed too. This is **consistent**, not evidence for any particular partition,
including the unauthenticated altar assignment. Different class histories can
also compensate; output equality alone does not certify synchronized states.

### Deck updates and the sparse-discrepancy alternative

General independent random per-letter shuffles lose almost all later equality
in the controls. The 13-symbol E1/W1 rejoin is strongly strained under a model
of independent uniform later labels (`83^-13` for that prespecified passage),
but that law is not a theorem about general deck ciphers. The run visits only
**ten distinct labels**. For one uniform random fixed discrepancy independent
of those visits, ten specified fixed labels instead have probability
`1/(83*82*...*74) = 1.133e-19`, not the per-position `83^-13 = 1.127e-25`.
Neither ensemble is established for the actual selected passage.

For common later actions, the label discrepancy is fixed:
`sigma = E inverse(D)` and `(E F) inverse(D F)=sigma`.
Outputs agree at sigma's fixed labels. The documented fixed-base hold/swap
family changes at most **3d** label correspondences after d aligned different
actions, allowing long rejoins without equal states. The old full-S83 witness
and its conditional probability bound remain valid; they are not rerun or
promoted to an Eye likelihood.

The new [conditional mapping checks](../results/divergence_text_hunt_20261023/DISCREPANCY_CHECKS.json)
add a useful restriction. If E1/W1 differs **only at 24 before 32**, its common
actions in [25,32) would require a fixed discrepancy moving at least **six**
labels. A single hold/swap edit moves only three: that sparse one-edit reading
fails. Likewise one edit at E4/E5 index 20 followed by common [21,27) actions
needs **five** moved labels. Two or more edits remain possible. E1/W1 [33,49)
has a consistent partial label bijection and at least five moved labels; extending
the common-action premise through 98 produces conflicts. E4/E5 [21,42) also has
a bijection conflict. These reject the **named unchanged-plaintext intervals**,
not the broad deck family or actual unknown plaintext.

### Quantitative controls and joint verdict

Eight literal English/Finnish sentence pairs cover one-letter, one-word and
larger changes, including the two exact E1/W1-inspired alternatives. The fixed
public seeds produce **57,600** pair/model trials across twelve rules, with
600 keys/tables per sentence/model. The simulation alphabet/order is lowercase
a..z, then å, ä, ö and SPACE (30); English sentences use its English subset,
and terminal punctuation is omitted. Synthetic class partitions constructed to
preserve the edited classes are explicitly positive controls; they provide no
partition inference or original-key gate credit.

For the English one-letter example, mean matches in the next 25 positions are
**25.00** for a position stream/shared-class control, **22.03** for a random
width-four table, **24.04** for sparse swaps and **0.31** for independent
per-letter deck shuffles. For the two-four-letter-word example the corresponding
means are **18.00, 12.18, 14.59 and 0.26**. The window tables are injective in
the current plaintext letter given the previous context; they do not merely
hash arbitrary words into potentially ambiguous current-letter readouts.
The general deck controls have no
matching suffix run longer than two in those two latter E1-inspired fixtures.
These are illustrative sentence-conditioned responses, not comparable fitted
probabilities for the Eye plaintext.

Control means use the 25 positions strictly after the first plaintext difference;
the real 56/900 statistic includes its first ciphertext divergence. Those are
different declared selections.

The classes overlap, and their plaintext/key distributions are unspecified.
There is consequently no identified likelihood ranking of the whole families.
The joint numbers are necessary-condition costs and explicitly stated ensemble
diagnostics; none supplies a recovered all-nine encoder. Compatibility here
concerns divergence masks; finite-window and ordinary stream examples do not
automatically explain no doubles, header semantics, flat frequencies or mod101.

| Mechanism class | Joint conclusion |
| --- | --- |
| Injective common position stream | Consistent with exact character substitutions; natural-language tail coincidence and no doubles need separate explanation. |
| Repeat skipping | Consistent in principle; state/cursor conventions change the predicted masks. |
| Width 2..6, non-cancelling support union | Excluded as an exact common explanation; minimum joint exception counts above. |
| General finite memory, including cancellations | Consistent; width four is an economical early E1 explanation, not an identified mechanism. |
| Shared-class deck shuffles | Consistent; requires class preservation or other state relations where plaintext equality is inferred. No partition selected. |
| Thoroughly mixing random deck controls | Strained by long/early rejoins under the sampled keys and declared random-output null. |
| General or sparse-discrepancy decks | Remain possible; the one-edit sparse readings above are specifically contradicted. |

## 3. Post-divergence coincidence and lag four

Across all 36 pairs, [first divergence, first divergence+25) contains
**56/900** equalities. Starting one position later still gives 56/900;
excluding the divergence itself without extending the end gives 56/864.
Removing the *whole* E1/W1 and E4/E5 comparisons leaves **28/850**, not 35.
The pinned Field Notes source names two cases but supplies no exact machine-readable
region exclusions. Its “35 versus about 12” cannot be independently reproduced
from those words alone. In contrast, its later **35/2,531** after distance 30
reproduces exactly, compared with 30.49 under uniform 83-way labels.

The [20,000-control null](../results/divergence_text_hunt_20261023/COINCIDENCE_NULL.json)
retains the complete opening tree, distinct sibling labels and no adjacent
repeats. It also preserves dependence among the 36 pair comparisons. Its early
means are **10.3775** and **9.7985** with/without the two whole pairs. There are
**0/20,000** scores at least 56 and **353/20,000** at least 28; add-one tails are
**0.0000500** and **0.017699**. These are exploratory diagnostics of a uniform
mixing construction, with historically selected windows/exclusions. They are
not fresh selection-corrected discovery probabilities, nor a null for all decks.

The [lag receipt](../results/divergence_text_hunt_20261023/LAGS.json) reproduces
**26** lag-four repeats (26/991 after markers; 26/1,000 including them), and
**15/550** after original index 50. Within-message lag coincidences and
between-message edit propagation are different statistics. Finite width four
does not imply `c[t]=c[t+4]`: independently keyed position/window tables give
1/83 at every lag. The width-four public control has **2,812/232,000** lag-four
matches, versus **2,795.18** expected. For a time-homogeneous random table the
expectation is instead `Pr(equal windows)+(1-Pr(equal windows))/83`; any excess
requires repeated plaintext windows or another specified relation. The earlier
twenty-lag sensitivity and community deduplication qualifications are retained;
the lag-four count is not independent evidence selecting w=4.

## 4. Local game and reference text hunt

The two WAK archives, current loose game data and the previously retrieved
October translation CSV were read locally. The historical CSV's exact
**1,011,269-byte/SHA-256 8400cf5323efce4b12ad4e9d1e8203ed838326f93cb3fac92b157f13479b9524**
identity was checked before parsing; its earlier manifest-signature limit remains.
Current loose content is not independently authenticated as stock installation.
The installed Finnish translation mod is separately attributed, not presented
as developer-supplied Finnish localization.

| Source | Extracted text files | Primary candidate records |
| --- | ---: | ---: |
| October WAK | 4,065 | 29,234 |
| October loose localization CSV | 1 | 13,029 |
| Installed WAK | 5,600 | 39,289 |
| Installed loose game data | 186 | 137,331 |
| Installed Finnish translation mod | 1 | 3,813 |
| Existing reference files | 8 | 83,515 |
| **Total** | **9,861** | **306,211** |

The [coverage supplement](../results/divergence_text_hunt_20261023/SUPPLEMENT.json)
adds 27,209 text-node/comment and unspaced-translation records, with overlaps
retained until normalized-value deduplication. There are 719 XML parse failures;
quoted values and lexical text nodes remain searchable through the declared
fallback. The official October/current main CSVs have 2,724/3,706 data rows
and no Finnish column; the local mod has 3,511 rows and a Finnish column.
Candidate records include overlapping paragraphs, sentences and source copies,
not 333,420 distinct authored passages.

The eight exact reference files comprise Finnish/English Kalevala, Finnish
Grimm tales (Gutenberg 45046), three Newton tablet/commentary extracts and the
two existing tablet/glyph-lore wiki snapshots. Public-domain credits, contents
and wiki boilerplate are retained in the primary search. Newton source text is
not redistributed. Malformed XML uses lexical attribute fallback; the supplement
adds lexical text nodes/comments and unspaced Japanese/Chinese/Korean cells.
All original selected text bytes remain available in ignored extraction files.
No binary executable string mining, image OCR, game execution, Lua expression
evaluation or arbitrary concatenation of unrelated texts occurred.

Three declared normalizations are searched: literal semantic strings; uppercase
Unicode letters with collapsed spaces; and uppercase letters only. Accents are
not transliterated. Complete entries, paragraphs, lines and sentence starts are
tested. Reference documents and English/Finnish translation pools additionally
receive every character offset. Every role must have enough remaining source
characters for its **complete** 98..136-symbol message. Duplicate normalized
whole values are collapsed; archived copies do not manufacture extra branches.

The primary ratio is one plaintext character per symbol. Ratios two and one-half
scale fork depths by floor and required lengths by ceiling. These are explicitly
**heuristic block framings**: 83 outputs cannot injectively encode all EN27
digraphs, and two outputs per character need not have individually injective
components. They supply no universal exclusion of fractionating/variable-unit
ciphers. The paired-output toy also cannot reproduce every odd mismatch boundary.

The exact-tree score is the number of the **36** required pairwise longest-common-
prefix constraints satisfied. An exact tree scores 36/36. The E1/W1 early-mask
score is correct binary positions out of **49**, of which 24 are already forced
by the candidate selection. For w=1 it tests literal plaintext equality; w=2..6
test non-cancelling window support. A separate [cancellation search](../results/divergence_text_hunt_20261023/CANCELLATION_TEXT_SEARCH.json)
uses the fixed sum-window rule and displayed EN27/FI30 alphabets at ratio one.
Unsupported characters reject that comparison without deleting positions.

The [consolidated counters](../results/divergence_text_hunt_20261023/SUMMARY.json)
cover **234 effective structural configurations**, with 36 supplementary
configurations replacing the corresponding primary unlabelled/CJK rows. They
contain **17,050,125** candidate starts and **11,118,084** pair/width comparisons.
These overlap across sources, normalizations, widths and start rules.

At ratio one, **all game/mod pools have zero exact nine-leaf trees** under
their declared starts. Reference entry/paragraph/sentence starts also have
zero; arbitrary character offsets do produce exact trees. The positive
ratio-one reference configurations have the following counted source-start
assignments, each with prefix score **36/36**:

| Reference pool | Literal | Uppercase with spaces | Letters only |
| --- | ---: | ---: | ---: |
| English | 185,159,941,738,632 | 42,951,631,085,940,888 | 2,077,327,605,600 |
| Finnish | 304,572,589,560 | 64,668,980,241,720 | 20,971,074,168 |

These are combinations of independent excerpts, not distinct coherent texts
or independent hypotheses. Pool labels describe source-file languages; English
credits can occur inside Finnish books. Every configuration and its exact
integer count is in [CANDIDATE_COUNTS.json](../results/divergence_text_hunt_20261023/CANDIDATE_COUNTS.json);
large counts are also saved as decimal strings to avoid floating-point loss.

**No ratio-one pair matches the 49-site early E1/W1 mask** under any tested
non-cancelling width 1..6. The best official English game pair scores **45/49**,
a historical/current version-warning wording difference (never/newer), not lore.
English reference leaders reach **47/49** and Finnish poetry **48/49**. The
separate fixed-sum screen has **26 effective configurations / 331,160 pair/width
comparisons / zero exact 49-site pairs**, with EN27 ordered A..Z,SPACE or FI30
ordered A..Z,Å,Ä,Ö,SPACE. No character or ciphertext was changed to fix a near miss.
The earlier current-English three-way negative in LORE_ALL_TEXT is corroborated;
the new coverage adds the historical table, source literals, other languages,
ratios, full tree and detailed masks.

The half-character **repeated-component toy** has five exact early matches in
the primary run, comprising four underlying source pairs: the flamer/shaman
asset filename lists; tongues/dangers; portals/virtues; and girdle/border in
Crawford’s Kalevala. One pair appears under two normalizations; the supplement
repeats the filename hit. All fail immediately at body index **49**, where the
toy requires the same equality status as index 48. This rejects the toy, not
arbitrary two-output encodings.

A proper two-output necessary screen therefore compares **whole output pairs**:
equal plaintext/window units must give equal tuples, while different units may
coincide in either individual component. Its [full-pair receipt](../results/divergence_text_hunt_20261023/FRACTIONATED_TEXT_SEARCH.json)
records **39 configurations / 13,666,722 pair/width comparisons** across widths
1..6 in plaintext units. There is **one** exact 49/49-tuple match over the entire
98-symbol E1/W1 comparison: uppercase letters-only Crawford passages at
normalized offsets **481277 / 576179**, containing through the portals and
through the virtues. Their starts cut PASSES and DISEASES. This is a coarse
equality match, with no individual output-component rule, cipher key or decoder.

It was read immediately, reported to the owner, and followed across all four
English reference documents. The [follow-up](../results/divergence_text_hunt_20261023/KALEVALA_PAIR_FOLLOWUP.json)
finds **13** other eligible occurrences of its twelve-letter opening. **Zero**
extend to E2 under both full E1/E2 and W1/E2 tuple masks, in either assignment
of the two fixed passages to E1/W1. The best joint third-message score is
98/100 tuple constraints, still a rejection under this rule. Thus the one
coarse pair does not extend even to the required opening trio, much less all nine.
This conditional rejection does not cover arbitrary stateful fractionation.

All **2,520** materialized root representatives received both early-mask scores.
The [inspection](../results/divergence_text_hunt_20261023/INSPECTION.json) records
**35 pair views and eight complete nine-excerpt views actually read**, plus the
coarse-hit contexts/third branches. The selected nine-text examples score at
most **78/91** combined early-mask positions despite perfect 36/36 prefixes.
They combine repeated poetry formulae, unrelated passages, Gutenberg notices,
wiki descriptions and cuts inside words; none is a self-evident shared message
text or a verified decoder.

The full counted configurations and candidate references, including formal
36/36 sets, are retained in ignored JSONL. Because the number of combinations
is enormous, **every individual nine-excerpt combination is not enumerated or
read**: all are counted by exact subtree products, share the stated prefix
score, and only up to 200 representative root sets per configuration are
materialized. The compact inspection receipt records what was actually read.
This is a deliberate bounded output limit, not a claim that trillions of sets
were individually inspected. Arbitrary offsets and UI/code templates make a
prefix-only fit weak evidence; none becomes a decoder or a full plaintext match.

## Validation, limits and stop

The [validation receipt](../results/divergence_text_hunt_20261023/VALIDATION.json)
compares the inverse-window dynamic program with **3,060** exhaustive binary-mask
cases through length eight, and the cancellation program with **756** exhaustive
masks through length six. It checks the planted nine-leaf tree's **72** exact
role assignments and all 36 longest-common-prefix constraints, rejects a missing
leaf and insufficient lengths, and recovers a planted E1/W1 width-four mask.
Additional witness assertions re-encode each cancellation mask. These are
algorithm controls, not unknown-original-key recovery or gate passes.

The final research-map build and all **11** map tests pass. The staged
artifact-budget check passes with **19 compact result files / 930,838 bytes**,
largest **347,687 bytes**; no generated source body or candidate dump is staged.
`git diff --cached --check` is clean. The canonical ignored-data manifest covers
**9,874 files / 273,465,142 bytes**, including explicit bulk-file hashes; console
logs are excluded to avoid hashing the manifest command’s own output. The
[regeneration commands](../results/divergence_text_hunt_20261023/MANIFEST.json)
record Python, imported source hashes, fixed seeds and the ordered phases.
The bounded research finished before its 14:35:32 UTC cap; commit and push
close the run, without starting the next proposed task.

No readable Eye continuation, complete cipher key, original-key recovery or
message re-encryption was obtained. Prefix alignment, normalization, cancellations,
shared classes and state discrepancy remain explicit alternatives. The source
negatives concern these editions, offsets, length rules and concrete masks;
they do not exclude authored text, other editions, translations, concatenations,
different header treatment or other finite-memory/deck mechanisms. No stopped
recovery campaign was restarted and no historical receipt was regraded.

The single best next proposed task is to derive a key-free equality-pattern
test separating a specified short-memory encoder from shared-shuffle decks,
using the authenticated shifted isomorph windows and public synthetic controls.
This run stops after documentation checks, commit and push; that proposal needs
new owner/orchestrator direction.
