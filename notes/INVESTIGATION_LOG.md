# Investigation log

## 2026-10-01: source acquisition and corpus verification

Inspected the repository: no files or commits, branch `main`, private remote
`vycdev/NoitaEyePuzzle`. No unrelated work to overwrite. Python 3.12.10;
standard-library tools only. No GUI or computer-use tools.

Archived the requested wiki, Xkeeper's 2021 engine-constant decoder, ngraham's
orientation JSON and numeric CSV, the original introduction, and first-party
community analyses by Capybar, Toboter, Lymm, and CodeWarrior0. See manifest.
Wiki browsing failed through the web reader; a direct command-line fetch
succeeded and preserved revision 84130. Google text exports lose figure
content; the introduction's HTML snapshot preserves its embedded figures.

Ported the integer decoder without executing downloaded code. Cross-checked
the orientation streams, every physical triangle, the numeric CSV, and the
introduction's digit rows. All agree: 3,108 eyes, 1,036 trigrams, nine messages.
Lengths are 99,103,118,102,137,124,119,120,114.

Next: quantify structure with matched null models; test physical reading
orders, successor constraints, cross-message sections, isomorphs, periodic
models, numeric feedback models, and game-coordinate alternatives.

## 2026-10-01: structural and algebraic experiments

The standard reading is unique among 36 up/down digit orders. Among all
4,320 digit-label/order settings, only the original labeling and its numeric
complement give a contiguous 83-value interval. Row-wise shuffled controls
(300 draws, all 36 orders searched each time) leave at least 188 values above
82, compared with zero observed. 144 alternative stream recuts recover only
the original trigram stream and its reversal; 39 columnar widths yield at
least five doubled symbols. Reversal is not excluded.

5,000 frequency-matched permutations reproduce the adjacency anomaly and
lag-4 excess. Conservative tails begin at index 51, omitting shared headers.
The lag-4 tail count is 15 versus a null mean 6.2584 (20-lag two-sided
Bonferroni p=0.04799). Under a uniform no-repeat Markov null it becomes
p=0.12797 after that correction. This limits period-4 conclusions.
Period-14 tail IoC=1.06998, pointwise p=0.36763; no scanned period 1..30
is significant against the family maximum. Equality-pattern mining remains
unusual against 500 prefix-preserving no-repeat nulls (maximum-score p=0.001996).

Exhaustive straight-numeric tests: 83 progressive slopes, 1,328 first-order
feedback settings (two directions, eight lags, 83 coefficients), 6,889
second-order settings, 27,306 shared arbitrary-keystream/affine-feedback
settings, and 7,200 direct binary-ASCII settings. Details and assumptions are
in `results/cipher_models.json`. Small plaintext alphabets are incompatible
with the stated numeric models. Mixed wheels and other encodings stay open.

Conditional unknown-wheel algebra reproduces a sharper contradiction:
the last-group 12-symbol core requires x26=x58 in any cyclic wheel if its
three occurrences have identical plaintext and constant relative shifts.
An explicit mod83 linear-combination certificate is checked by a unit test.
Dropping relative position 2 OR 6 removes the forced collision, showing how
an imperfect match could rescue this assumption. The first-group core has
six occurrences and rank20, with no forced collision. No pass establishes
a fully bijective wheel or a decoded plaintext.

An authored synthetic 83-card action model round-trips, visits all 83 labels,
forbids adjacent doubles, and preserves isomorphs. It is a mechanism witness
and positive control only; it is not fitted to the eye messages. Coordinates,
transition tables, and direction walks are preserved as CSV, without GUI use.

Raw source bytes are now explicitly exempt from Git newline conversion so
hashes remain valid after checkout. The initial commit used the account's
default newline conversion; the next commit restores all raw blobs exactly.

## 2026-10-01: construction leads

Independent reconstruction of maximal base-7 chunks reproduces all 150
published unsigned64 constants, including every boundary. This closes a
simple hidden-information hypothesis in variable storage chunk lengths.

A recent [mvelzel workbench](https://github.com/mvelzel/eye-vibe) reports
checksum and Snow White hash clues. Reproduced E1/E3/E5 sums 4040/5656/4545
and the marker-stripped prefix-trie sum 37774 over 918 edges: all divide by
101. First label-permutation nulls are recorded in `results/construction.json`;
the broader offset/direction sensitivity audit remains to be completed.

The usual reflected CRC32 of `lumikki` is 0x5bfc21b9 and does not match.
CRC-32/BZIP2 is 0x7486f6ac; its big-endian digest bytes 74 86 f6 ac match the
little-endian high word 0xacf68674 of E1 chunk0. Variant AND endianness matter.
This is an arithmetic match, not proof that the word was used as a key.

## 2026-10-01: wider construction and memory checks

Expanded the mod101 null to 14 forward/reverse prefix tries, offsets0..6,
plus primes3..257 and any zero-residue message subset of size at least3.
Both free-label and marker-fixed policies have 3/20,000 exceedances;
add-one p=0.00019999 for this declared family. The raw trie, nearby offsets
and reversed tries do not reproduce the selected forward offset1 closure.
The nine frequency vectors have F101 rank9; adding the trie gives rank10.
This is algebraic independence, not proof of probabilistically independent
checksum events. Historical search degrees of freedom remain unknown.

Tested straight affine adjacent-plaintext memory independently of message
initialization: 6,889 settings per message, optimizing each starting state.
The generous necessary lower bound on alphabet size is57. Letter-sized
models fail; large units and unknown mixed ciphertext lookups remain open.

The CRC catalogue independently confirms the implemented BZIP2 parameter
set and check vector. Archived the pinned mvelzel README and two lore pages,
bringing the raw source inventory to21. Related Finnish/English glyph systems
and tablet cribs do not establish the language of these messages.

Added LF-stable generated files and a Git-blob hash verifier. Full pipeline
passes all18 tests. The remaining release gate is fresh-checkout reproduction
and remote synchronization verification; its result will be recorded below.

## 2026-10-01: fresh-checkout release verification

Pushed research commit `244d8ce`, then cloned the configured GitHub remote
into ignored `scratch/reproduction-checkout`. Ran the complete offline
`scripts/run_all.py` pipeline there with Python3.12.10: all18 tests passed.
`scripts/verify_reproduction.py --git-snapshot` verified all21 source files
and all13 generated artifacts against their SHA-256 records and Git blobs.
The fresh checkout stayed clean after regeneration. The scratch transcript
is local diagnostic output; the permanent checks are the committed scripts,
hash manifest, test suite and this record.

The investigation meets the original objective's unsolved-case deliverables:
organized evidence, reproducible experiments, bounded exclusions, promising
leads, limits and prioritized next steps. No full decoder is claimed. Final
documentation is committed and pushed without rewriting shared history.

## 2026-10-01: full-solve stopping condition resumed

The user rejected the earlier fallback completion and explicitly required
a full solution. The active goal is now a verified decoder for all nine
messages. `COMPLETION_AUDIT.md` is marked historical; no research milestone
will satisfy the active stopping condition. See `SOLVE_GOAL.md`.

New independent header work reproduces the factoradic2/12,096 survivor
count, the East5-first graph trail, prefix-cluster collation and candidate
cyclic-BWT text `!Fi`. The common fixed centre is automatic for ranks<120.
The finite enumeration does not correct all retrospective representation
and semantic choices. No body decoding follows.

Final-row gap11 anchors75/81/48 reproduce their marker differences27/77/33.
A clean loop means11 distinct values then a return to the first. Exactly
two occurrences in the full trimmed body fails E4, and an unqualified
"unique gap11 pair" fails W4. The simple-loop qualifier selects the reported
records; this selection and trim21 remain retrospective. Their bridges
have lengths20/21/20 and equal first17 signatures; the late phase has a
shared30-symbol equality signature.

Local installed-game evidence now checks the raw constants directly:
all150 low words and146 nonzero high pairs match in the compiled initializer.
An isolated Unicorn emulator runs allnine constructor branches with three
coordinate inputs, substituting only vector append and stopping before
unpacking/rendering. All150 full words match in every relevant branch.
Noita is never launched. The installed EXE has `.detour` sections and is
not authenticated stock; the developer EXE lacks almost all payload words.

The next test broadened straight feedback to arbitrary lookup F rather
than linear coefficients. It checks mod83/101, lags1..4, raw and arbitrary
injective ciphertext coordinates. All raw combinations are inconsistent
under the registered same-plaintext correspondences. All combined mixed
versions force collisions, even after omitting the first lag positions of
every window to allow entry resets. Boundary-policy sensitivity is preserved.
Independently of motif correspondences, raw consecutive-alphabet bounds are
71..72 for a common F and54..56 for message-specific F (mod83); mod101 bounds
are80..83 and66..68. Large/nonconsecutive alphabets and hidden multi-symbol
state remain outside scope. Both fields pass raw/mixed planted controls.
Twenty-four tests now pass, including corpus-based certificate reconstruction.

The previous goal turn is progress: it changed authoritative source/data/code
state, added direct native-array evidence and narrowed body models. The
decoder remains unknown. The goal remains active.

## 2026-10-01: independent mechanism and provenance review

The independent sparse feedback implementation reproduces192 original audits,
114 saved linear-combination certificates and16 circular-alphabet bounds.
The four short collision sums cancel feedback terms over the integers.
Typed-header/message-specific functions materially change the conclusion;
two-symbol lookup/separable forms pass necessary correspondence tests.
Forward raw pair feedback still needs at least30 consecutive codes mod83
even per message, while reverse body per-message pair feedback remains open
at27. Shared keyed reductions are being tested separately.

The fresh cached-depot audit matches full file sizes/SHA1s and every chunk
for release EXE15/15, developer EXE17/17 and WAK52/52. The complete Eye
constructor lies within one matching release chunk. All five inspected
cached manifests have empty signatures; cryptographic authentication remains
unavailable. `.detour` presence alone no longer supports a patching concern.
The read-only audit was independently rerun and its JSON matched exactly.
No game executable was started or distributed, and no account files were read.

The moving-hold emit/swap/B model admits only hold cycle lengths1,37,69,74
under the observed repeat distances. The moving cases need35/66/70 common
plaintext coordinates, excluding small common alphabets without motif
assumptions. An independent simulator validates all138 planted cases and
25,128 short-gap actual-coordinate identities. See `DECK_ORBIT.md`.

The exact hold-fixed graph handles arbitrary unknown B83, unknown hold and
arbitrary nonconsecutive codes. Rich supervised controls recover all83
conjugated base entries and a wholly withheld115-symbol message. Sparse
matched controls recover the true hold and64 base entries but not the full
key. Exact Eye collision certificates reject the conjunction of the model
and registered plaintext equalities; a no-motif K27 test times out on both
the unknown-key positive and the Eyes. Timed solver evidence stays separate
from deterministic offline certificates. E4/E5 late30 withholding has14
pre-implied and16 newly withheld equalities, not30 independent columns.

Dense integer vectors in the original feedback JSON were compacted to single
lines. Comparing parsed objects against the committed version proves all
certificate data unchanged; bytes drop from5,119,802 to1,505,530. The active
goal still requires an actual all-nine decoder and content.

The independent fixed-hold verifier validates every compact certificate,
reduces the contradiction to E4/W4 late30 relative columns0/22, and proves
that separate initial decks cannot repair those two correspondences when
physical B and plaintext coordinates remain common. It checks6,724 pairs
of independently allowed hold-card labels per marker policy. Rich/sparse
controls, the14/16 holdout overlap and every moving-hold witness also pass.
`results/holdswap_verify.json` is deterministic and imports no inference code.

A stationary homophone union probe uses218 registered aligned pairs and
forces one73-label class plus10 singletons. Three/four-card letter pools fail
conditionally. Fixed per-letter cyclic pools with arbitrary message phases
also fail a projected successor identity2->6 versus2->11; optional class
merges cannot repair it. Valid/mutated plants separate the static and cyclic
conditions. No random homophonic model is excluded without the motif premise.

The reverse pair reduction now has exact finite minima: shared inverse scale
plus message shifts needs32/40 consecutive ranks mod83/101; normalized
message-specific inverse scales plus shifts needs28/32. The normalized
affine form scales plaintext and feedback together; independent feedback
scales are outside scope. Tests use no motif assumptions. Forty-eight tiny
explicit enumerations, nonlinear nine-message positives at both moduli and
4036 independent witness re-encryptions pass. The842-entry shared table
retains739 singleton contexts, each allowing an arbitrary plaintext rank.
The feasible tables are capacity witnesses, with no meaningful reading.
Optional SMT timing is separated into `reverse_pair_solver.json`; the finite
rebuild reads no prior output and needs no dependency.

A complete affine-action GAK decoder now has exact supervised key recovery
and three full-nine-message planted controls. Random field83/101 action keys
and nonlinear label maps recover all26 actions, infer the normalized initial
top, and decode a wholly withheld ninth stream given coordinates. A separate
translation-orbit plant recovers the entire unknown83-label map and then all
actions. Materialized full-deck replay independently checks the recurrence.
These are recovery controls, not an Eye candidate. The actual shared-coordinate
affine-window test remains under study.

The fixed hold plus arbitrary82-cycle now has exact no-motif four-label
capacity certificates: every valid hold needs at least36 common arbitrary
code coordinates (five need37 and one38). The27-code positive verifies all
1027 ciphertexts and its bound accepts the true key. An unknown-key training
cardinality fit fails held-out plaintext, so it is not promoted as recovery.
The offline pipeline remains headless. New writers
explicitly use LF; normalized JSON objects are unchanged, and dependent source
hashes are regenerated before committing. The all-nine solve goal stays active.

## 2026-10-01: remote checkpoint and finite affine recovery work

Checkpoint `1b93732` was pushed to GitHub and cloned into a fresh disposable
checkout. Its full offline pipeline exited0, passed all28 tests, regenerated
23 artifacts, and verified26 raw snapshots plus six optional archived audits
against the committed Git blobs. The fresh checkout remained clean. The
captured run is `scratch/fresh-1b93732-pipeline.log` in the working repository;
the ignored disposable clone is preserved for comparison.

The shared-coordinate affine-window formulation was independently audited
against all16906 affine permutations over fields83/101 and two fully
materialized nine-stream positives. Bounded word search finds no certificate
through depth6. Known-coordinate SMT plants pass; hidden-coordinate plants
and the Eyes time out, so their timings supply no exclusion or recovery.
Six named optional trials and their original file hashes are archived apart
from the deterministic output. A new reference-action elimination search is
being checked against matched unknown-coordinate controls.

The arbitrary fixed-base four-heavy-label DP has a common support floor18
over all82 allowed holds. Specific41+41,27+27+28,20+20+21+21 cycle partitions
need36,35,35 codes. This necessary relaxation deliberately permits reused
nonheavy labels across cycles; its18-code optimizing assignment is not a
realizable key. An independent mathematical review confirms the relaxation
direction, and explicit small union/partition controls pass. No plaintext is
recovered, and the complete all-nine solve goal remains active.

The follow-up coordinate propagation strengthens the earlier affine pass to
an exact conditional exclusion. Only original maps12/13/6 are needed.
All82 F83 and100 F101 nonzero multipliers cause injection collisions; a
separate implementation replays every original edge and field operation.
Sparse matched positives retain their true branch without recovering the
whole map. Richer controls at both fields recover all83 hidden coordinates
and verify a wholly withheld fourth action map. The direct signed-commutator
linear system has rank4 for the Eyes and is independently marked incomplete.

A new rotate-to-selected then common fixed-shuffle decoder tests2022 cases
with337 declared fixed shuffles and six source orders. All1027 body ranks
are decoded in each case, and the minimum common support is81 even after
dropping every first body event. A separate card-to-position implementation
checks every support count and proves initial cyclic-rotation invariance.
All3081 positions of three known-key positives and all337 shuffle roundtrips
pass. Unknown initial shuffled order remains an active recovery target.

The enumerative rank-deletion channel also has a complete numeric/byte
roundtrip. Across672 frozen framings it yields no full-nine printable UTF-8
or validated decompressed text. Four byte controls recover complete payloads
and reencryption; the one zlib-looking Eye header fails actual decompression.
All outputs remain headless, source hashes are frozen, and no full Eye decoder
or plaintext has been recovered. The solve goal remains active.

Research checkpoint `32e3bfd` was pushed and fully rebuilt in a fresh remote
clone. All30 generated artifacts,26 raw snapshots and seven optional audits
match the committed blobs;28 tests pass; pipeline exit is0 and Git remains
clean. The captured full run is `scratch/fresh-32e3bfd-pipeline.log`.

The adjacent rotation rule has genuine supervised initial-order recovery:
known numeric positions for only the first eight streams identify all83
initial slots and predict all113 positions of the wholly withheld ninth.
Twenty shuffled-order stress controls pass, with relative and absolute
simulators agreeing. Both hidden-position matched calibrations time out.
The optional records (two affine-coordinate and four adjacent-deck trials)
are now archived with original hashes. Blind key recovery and an actual
all-nine Eye plaintext remain unresolved.

An independent predecessor-anchor check found the full-word timing assumptions
in late maps12/13 inconsistent with fixed-slot permutation emission. The
east4 predecessor26 returns at window-relative22/26, while neither comparison
has those predecessor returns. Allowing a different first action removes
the conflict and leaves191 suffix-action equalities. All14 ordinary ciphertext
maps remain valid necessary group relations, with their first output serving
as the suffix predecessor anchor. Three hundred random actual-deck controls
and a separate projective derivation verify this weaker interpretation.

Under those suffix assumptions, the revised common-reset fixed-hold graph
still excludes all83 holds with162 equality columns from maps0..12 only.
The withheld map13 contains16 new and13 already implied suffix columns.
Its matched true-key positive accepts the correct hold and62 forced base
entries, without promoting those partial entries to a recovered full key.
The old separate-reset two-event certificate does not survive the entry trim.

The projective F83/F101 extension exhausts894786 third-parameter branches;
all reject with independent trace replays. Dense controls recover hidden
coordinates and withheld maps. Sparse/partial controls stay incomplete.
The long finite search is a separately archived optional audit, while the
fast two-parameter/default checks rebuild offline.

The source-selected collision rule with adjacent plaintext memory and a
period-four key is rejected for consecutive numeric widths27/39 by164 exact
empty-difference certificates, without motif assumptions. The safe relaxation
allows arbitrary common position keys and independently relaxed collision
prefix paths. Actual nine-stream positives and exhaustive tiny cases pass.

An independent adjacent-swap return graph excludes only the frozen contiguous
English27 numeric-rank family, using the east1 gap3 card48 return. It leaves
three other declared codebooks possible. Its240 exhaustive endpoint checks,
364 literal tiny witnesses and6576 actual full-deck return paths agree.
Blind83-card key recovery and full Eye content are still unresolved.

## 2026-10-01: calibrated backends, reset phases and tail-history proofs

Checkpoint `09ae09e` was pushed and rebuilt from a fresh remote clone.
All36 generated artifacts,26 raw inputs and ten optional audits match the
committed hashes;28 tests pass and the clone remains clean. The full
capture is `scratch/fresh-09ae09e-pipeline.log`.

The pure-BV adjacent formulation recovers a blind11-card key and31 wholly
withheld ranks; independent cvc5 eager backends also recover it. Both full83
matched-positive backend attempts time out. The stochastic optimizer fails
its11- and83-card calibrations. Saved successful keys replay without a
solver; timed attempts remain optional archived evidence. No Eye candidate
or exclusion is inferred from failed calibration.

The linked adjacent-return filter propagates domains through all consecutive
returns. It adds no exclusion beyond the fixed0..26 rank family. An
independent reviewer found a generic proof-log replay boundary bug on a
repeated-variable tiny case; each saved reduction now records its explicit
pass. That three-pass contradiction is a literal enumerated regression
control. Eye outcomes are unchanged. Nonempty domains remain incomplete.

Three frozen marker/reset alternatives for fixed-hold rules reject all249
holds under162 training suffix columns. Actual matched positives verify all
3,090 physical outputs and signed reset-frame powers before Eye inference.
Neither arbitrary independent reset phases nor arbitrary header encodings
are swept into that finite exclusion.

The new prefix-reversal/left-one decoder has proper blind11-card recovery.
Its83-card frozen ASCII alphabet fails the exact minimum-return bound25,
independent of motifs or initial keys. The generic selected-to-last,
tail-preserving family has a key-free distinct-suffix invariant. Two direct
single retained equalities force rank70 versus at most63 and rank77 versus
at most69. Both survive two omitted entry actions (177 columns total), and
each works with independent initial decks and unrestricted rank codes.
Literal controls and two independent implementations replay the proofs.
The equal-action premise remains conditional, and no Eye text is recovered.

The user supplied FuryForged's40-minute video `RI9DDwTVcBI` and described
the whole video as interesting. Public title/author/description were read;
direct captions returned empty text and the transcript precondition failed.
The spoken claims have not been inspected. Its broad Eyes/cauldron/background/
hermeticism framing prompts a primary-source lore check, not a new cipher
assumption. The all-nine solve goal stays active.

The expanded41-artifact full offline pipeline completed with exit0 and all
28 tests passing. Its captured output is `scratch/checkpoint-41-pipeline.log`.
Fourteen optional audits are preserved separately; successful backend and
prefix keys replay through stdlib-only commands in the normal pipeline.

## 2026-10-01: lazy-key calibration and finite local-text sources

Checkpoint `29a5920` was pushed and fully reproduced from a fresh remote
clone:41 generated artifacts,14 optional audits,26 raw snapshots and28
tests all pass; the checkout remains clean. The captured run is
`scratch/fresh-29a5920-pipeline.log`.

Lazy adjacent-rotation key search exhausts its proper blind11-card fixture
in7,629 nodes and recovers exactly one complete relative key. All31 held-out
ranks match. Equal100k-node diagnostics reach at most51 assigned83-card
labels but remain unknown; the earlier30-second run also remains unknown.
No Eye search or exclusion follows. Nine timed attempts remain optional;
three saved SAT keys replay without solver dependencies.

Prefix reversal/right-one passes its necessary two-return rank screen.
All32 all-rank branches and one frozen-ASCII branch survive each declared
policy. Explicit six-rank witnesses are capacity assignments, not physical
deck keys. Independent literal controls replay4,108 planted emissions.

The optional local English-book pool contains41 CSV records, including
duplicate keys retained as separate records. Three normalizations and all
contiguous exact-body-length excerpts fail the stated selected-rank,
injective-character/common-reset prefix test, already at the E1/W1
24-character divergence. A separate177-character conditional motif lane
empties all first-group domains. Root independently parsed the raw CSV,
recomputed all108 prefix counts, and reproduced the final AC3 domains.
The CSV has no Finnish column. No source excerpts or video spoken claims
are exported, and the full Eye solve remains open.

The separate all-English-cell assessment includes3,706 cells (3,686
nonempty) and preserves every duplicate record. Binary prefix support
appears under two policies, but no shared prefix supplies three distinct
next characters for either required24/20 three-message branch. All six
exact triple supports are zero under the selected-rank/injective/common-reset
premise. Root independently reproduced108 binary counts,27 pool sizes and
the six triple certificates from the CSV with separate normalizations.
The new producer's240 Cartesian triple controls and full second byte-identical
run pass. This optional source audit adds no Eye key or plaintext.

## 2026-10-01: higher returns, delayed constraints and corrected Finnish source proof

Checkpoint `939f54b` was pushed and independently rebuilt from a fresh remote
clone. Both the full pipeline and Git-snapshot verification return0;
43 generated artifacts,17 optional audits,26 raw inputs and28 tests pass.
The checkout remains clean; capture is `scratch/fresh-939f54b-pipeline.log`.

The right-reversal filter adds469 consecutive-return words to1,009 exact
two-step rows. All six rank/reset/equality policies retain nonempty domains;
the all-ranks cases add no higher-return narrowing. Independent scalar
replay verifies1,434 reductions, and root's position-dictionary simulation
matches360 domain cases and6,979 literal words. No key is recovered.

Exact latent-child token relations and injective matching strengthen the
lazy adjacent search. Independent complete tiny-key searches and interval
images preserve every genuine key. The frozen83-card plant still gives
unknown; the controlled100k-node run costs about5.4 times the baseline.
Its two saved unique11-card keys replay all withheld ranks. Timed records
remain optional and no Eye search or exclusion is inferred.

The older Lumikki source fingerprint included full-entry constraints beyond
the corrected177-character premise. A new finite proof instead uses14
retained equalities from maps3/4 and requires E2 body46..52=body81..87.
All eight frozen title/diacritic/space framings of the Finnish story have
zero qualifying length117 excerpts, without prefix/reset/deck assumptions.
Root's first terminal-based check corrupted Finnish literals; its replacement
file-based review uses explicit Unicode codepoints and reproduces every
normalized hash/length and E1/W1/E2 count. No published result uses that
invalid terminal check. The exact public Gutenberg source is now snapshot27;
original sources stay unchanged and raw CRLF bytes are preserved by -text.

The expanded46-artifact offline pipeline completes with process exit0 and
all28 tests passing, captured in `scratch/checkpoint-46-pipeline.log`.
Eighteen optional audits remain separate; saved SAT keys replay with stdlib.
The27-entry source registry matches the manifest exactly, and generation
reads the archived Finnish source without a cache, game or network dependency.

## 2026-10-01: exact path failures and online reuse

Checkpoint `1681f3f` was pushed and fully rebuilt from a fresh remote clone.
The pipeline and committed-blob verification each return0;46 generated
artifacts,18 optional audits,27 raw sources and28 tests pass, leaving the
checkout clean. Capture: `scratch/fresh-1681f3f-pipeline.log`.

The support-only adjacent probe preserves the existing100k-node traversal
and outcome exactly. Of89,452 frozen-Q failures,67,719 repeat an exact
path-token conjunction under different off-path decisions. The projection
is sufficient, not proved minimal; every failure retains its latest decision
and allows no immediate backjump. Unknown-codebook, propagated-domain and
equality failures are outside this certificate rule.

Independent review checks all16 tiny complete survivor sets against1,152
physical keys,120 additional failures against392 outside completions and
551 initial heads, and all26 archived83-card certificates through5,616
physical replays. The fixed token0 anchor preserves numeric first-rank
freedom. Root reruns the deterministic default and26-certificate stdlib
replay with exit0; all four producer/archive hashes match the frozen review.
The normal pipeline now includes these controls and certificate replay.
No Eye key, plaintext or cache-performance claim follows from projection.

The online fixed-prior cache groups only failures discovered in the current
search. It filters token candidates after unchanged baseline card scoring;
no archive frequency, true key or numeric plaintext enters inference. At100k
visited83-card nodes it skips154,314 candidate calls and processes134,807
trie edges but still finds no candidate. Skips are not visited nodes, so this
is not the same raw traversal extent; concurrent21.666/11.200-second values
do not establish an isolated speed ratio. All70,229 unique original83-card
clauses are path-replayed before insertion. Only saved examples are exported
and covered by offline replay; the full dictionary is not archived.

The separately frozen fixed-Q11 fixture exhausts uniquely with learning
on/off in51/53 nodes and correctly predicts all31 withheld ranks. It is an
easier known-prior fixture, not the previous unknown-K4 calibration. Root's
independent literal encoder/decoder matches48 additional full tiny searches,
5,220 physical keys,105 learned clauses and403 matching completions. Default
and archive replay return0 with the frozen source/result/note/archive hashes.
Their normal-pipeline commands preserve the timed observations without
rerunning large searches. The expanded inventory is48 generated artifacts,
20 optional audits and27 raw snapshots; the all-nine solve remains open.

The full48-artifact pipeline completes with process exit0 and28 tests pass;
filesystem verification covers all95 raw/generated/optional files. Capture:
`scratch/checkpoint-48-pipeline.log`. A separate reviewer verifies800 cache
conjunction cases,448 physical replays of the eight archived examples and
354 saved-key events, including withheld streams, against the frozen hashes.
Readable creator testimony is now linked in `SOURCES.md`; it supplies no
generator, key or solvability guarantee.

## 2026-10-01: exact prefix-state inversion, native calibration and two finite exclusions

Checkpoint `77018c8` was pushed and fully rebuilt from a fresh remote clone.
Both subprocesses return 0; 48 generated artifacts, 20 optional audits,
27 raw snapshots and 28 tests pass, leaving the checkout clean. Capture:
`scratch/fresh-77018c8-pipeline.log`.

The piecewise wheel probe gives independent offsets to each segment after an
aligned erroneous action. All 436 zero/one/two-boundary choices retain signed
injectivity contradictions. The boundary is before the changed output;
entry actions remain free and final-action errors are excluded. Original
families and ciphertext are unchanged. Tiny permutations and 10,152 literal
plant emissions validate arithmetic and timing; a separate no-import replay
reconstructs all 2,037 certificate terms directly from the corpus.

The sparse collision probe freezes Q={0,33,...,58} before controls. Its pair
difference sets are all Z83, so the old binary test cannot reject this prior.
All 82 scales and 83^2 independent trio offsets nevertheless fail the relaxed
common-center condition. The archive contains a covering empty-intersection
witness for every one of 564,898 candidates. Root separately reconstructs all
center sets from the corpus and verifies every witness without importing the
producer. Another reviewer checks 6,312,267 earlier nonempty intersections;
four actual encodings retain their true phase pairs across 4,108 outputs.
No repeated-plaintext premise enters this exact numeric-family exclusion.

The portable C++17 baseline receives only a public ASCII instance. Its 37 tiny
and boundary controls match all Python metadata, counters and key sets; 35
exhausted cases also match literal permutation enumeration. An isolated
sequential 100k-node 83-card comparison has identical counters and unknown
status, with 7.200862/0.448964-second Python/native measurements. The already
installed compiler was used; no dependency was installed. Default archive
replay is compiler-free and does not reproduce elapsed timing.

Prefix-state inversion proves 81,630 exhaustive tiny cases, 244,890 inverse
events and 401,034 compatible initial-head replays, plus 3,200 larger random
events. Supplied-state positives are calibration inputs, not recovered keys.
The first-trio suffix projection retains 248 events and 40 equalities, observes
79 labels, and loses 151 original equality columns. Its 100k and one fixed
10m-node native attempts both remain unknown with maximum assignment depth
30. The latter processes 12,102,276 edges in 37.742815 seconds. No candidate,
long Python rerun or Eye search occurred.

The stable public validator checks all 24 unseen-identity completions, allowed
heads, prefix ranks and original first-eight/122-column constraints before
truth or the wholly withheld ninth stream. A supplied true-state control
retains one cyclic key and 27 physical heads; this is neither inference nor
global uniqueness. Independent actual-code enumeration matches 400 tiny
templates/3,750 keys and 12 multiple-unobserved templates/5,880 keys, including
672 completions. The original 100k recipe's unused all-nine evaluator is
preserved and disclosed: its run had no candidate, so it never evaluated one.
The subsequent 10m archive uses only the corrected public-training filter.

These additions bring the inventory to 51 generated artifacts and 22 optional
audits, with 27 raw snapshots and the existing 28 tests. Unknown remains
unknown; no Eye decoding or full-solve completion is claimed.

The independent wheel reviewer reconstructs all frozen windows directly from
the raw CSV, verifies all 436 certificates/2,037 terms and every dense rank,
and checks separate physical changed-action/final-action/transposition
controls. The full 51-artifact pipeline returns 0 with all 28 tests passing;
filesystem verification covers all 100 raw/generated/optional files. Capture:
`scratch/checkpoint-51-pipeline.log`. Native archives replay without compiling
or repeating their large timed searches.

Checkpoint `804b6bd` was pushed and fully rebuilt from a fresh remote clone.
Both subprocesses return 0, all 51 generated/22 optional/27 raw hashes match
the committed blobs, all 28 tests pass, and the checkout remains clean.
Capture: `scratch/fresh-804b6bd-pipeline.log`. This verifies the new replay
commands without a compiler, ignored executable or local game installation.

## 2026-10-01: shared future-move proof and equivalent second-output framing

The future-hit filter freezes pre-event horizon 24, inspecting at most 25
selectors after an exact post-emission checkpoint. Every future emission
contributes to E, each path gets a separate budget, and unknown coordinates
are skipped. A card ends at rank0 after being hit as successor; another hit
at the next step requires rank N-1. Thus the frozen prior permits at most
ceil(i/2) hits per card. A current-domain internal hole can still admit both
correction directions, so the code leaves that OR unforced. The prior guard
is essential: Q={0,82} has a positive three-consecutive-hit counterexample.

The joint negative control forces two hits on each of three distinct cards
before event5, exceeding the total budget although every individual bound
passes. All 720 outside completions of its N11 analogue fail. Owner defaults
match 36 complete tiny fixtures; an independent absolute-slot oracle checks
72 fixtures/20,736 physical keys, including priors excluding N-1, and all
403 surviving keys agree. It also checks 4,990 visited partial states,
181,656 partial-coordinate/domain-hole cases and 120 ASCII true witnesses.
Another reviewer reconstructs both strict certificates and all three saved
actual failure certificates without importing the producer.

The one isolated sequential 100k-node comparison remains unknown in both
variants. Baseline/filter timings are 7.294457/23.459976 seconds. The filtered
run reaches 33 assigned cards versus 51 and rejects 75,218 states individually;
there are ZERO actual global-budget rejections. It examines 11,386,561 future
events. No native port, Eye run, timing-based tuning or larger cap follows.
Source/result/archive remain frozen before and after the measurement.

The second-anchor proof preserves the same key family by mapping omitted
p1 to the first ciphertext card's token j=(1-p1) modN. Both first labels are
derived from public training data; the planted labels are 69/61. The engine
adds the actual unexposed card and its unused unary tokens to Hall/MRV,
with no fake event or selector. Its public scope requires that card to recur
later, preventing terminal completion from leaving its domain unchecked.
All 122 original columns survive rebasing; 914 events become 906. First-head
freedom remains explicit, and unknown-support palette models are outside scope.

The owner's 116 cycle bijections, 7,962 head/tail replays and 36 complete
fixtures/10,368 physical keys all pass, with 108 survivors and 61 latent unary
additions. The supplied 83-card inverse control is capacity only. The single
alternate 100k-node attempt is unknown/max29/no candidates, with six latent
additions and zero candidate-token removals. It reuses the archived baseline
counters and reruns no baseline. Its 5.332957-second telemetry is a separate
measurement, so no isolated speed ratio is claimed. Public original-training
validation precedes any ninth/truth comparison; neither ran on this unknown.

An independent second-anchor implementation checks 596 cycle bijections,
2,448 physical heads and 154,728 literal events. Its 24 exhaustive tiny
fixtures cover 6,912 keys; all 72 survivors match, including 26 latent unary
additions. It also verifies the referenced baseline archive hash and all
13 counters. The full 53-generated/24-optional pipeline returns 0, verifies
all 104 raw/generated/optional files and passes the existing 28 tests.
Capture: `scratch/checkpoint-53-pipeline.log`.

## 2026-10-01: whole Finnish archive and fixed full-training native calibration

The Finnish source pool includes the complete frozen anthology, Gutenberg
markers and paratext. Uppercase A-Z plus Finnish Å/Ä/Ö, and one-character
Å/Ä/Ö folds to A/A/O, are each tested with letters alone and collapsed spaces.
No excerpt, title or story crop is selected after seeing a match. E2's minimal
seven-character repeat retains 39/62/40/70 excerpts; the exact prefix24 and
three-way next-character premise retains 28/48/28/48 ordered triples.

The predeclared next filter uses only the five first-trio one-entry-trim
windows, forty paired characters. All 152 triples fail every map separately;
map0 covers all six/nine/six/nine participating E1 offsets. Root's separate
implementation imports no producer, reconstructs the six raw CSV patterns,
all four normalizations, every source pool and ordered assignment, and all
6,080 comparisons/mismatch hashes. It verifies the raw snapshot hash and
8,791 CRLFs. No source text or guessed plaintext is exported; the exclusion
depends on the explicit character, reset and motif premises.

The separate original-first-eight native recipe fixes 914 events, 825 trie
edges, 83 labels, 122 equality columns and Q={0,33,...,58}. Independent
pre-execution parsing finds that only the node cap differs from the verified
native baseline. The existing executable and all engine/wrapper/base hashes
match; no compilation, engine change, pilot, baseline rerun or key input is
used. Persistent start/output guards protect the single 100-million-node run.

That run finishes normally as UNKNOWN at exactly 100,000,000 visited nodes,
max51 assigned cards, 11,949,441 branches and 88,050,557 pruned states. It
processes 122,547,305 trie edges and checks zero terminal permutations.
No candidate reaches public validation or truth/ninth comparison. Optional
469.209566-second elapsed telemetry is nonisolated and supplies no speed ratio.
Root independently parses all thirteen raw counters and bindings without
importing the producer, verifies the prior input's sole cap difference, and
checks the empty validation arrays. Default replay runs no search and requires
no compiler or executable. Full-size blind recovery remains unproven;
this run justifies no Eye key search or automatic cap extension.

A separate local scratch diagnostic projects nonconsecutive successor hits
onto initial post-anchor coordinate differences. Its hit upper bound is the
sum of ceil(run_length/2) over prior nonemission runs for each card. Exact
cyclic-difference closure and anchored matching remain necessary relaxations,
without motif equalities or key search. Both first-eight inputs pass, with
83-card matchings. Closure removes only 72 supported residues in the plant
and 48 in Eye; no key or exclusion follows. An independent ordinary-set
implementation rebuilds every direct bound and checks both fixed points.
The modest narrowing is retained locally in
`scratch/static_coordinate_assess.py` and its JSON, outside the default
pipeline and archived evidence inventory; no per-node filter or benchmark
is added. Initial key tokens and post-anchor coordinates differ by swap01.

The full 54-generated/26-optional pipeline returns 0, verifies all 107
raw/generated/optional files and passes the existing 28 tests. The native
100-million-node evidence is replayed without a compiler or search rerun.
Capture: `scratch/checkpoint-54-pipeline.log`. The all-nine solve remains
active, with no recovered Eye key or plaintext.

Checkpoint `9eaf74d` was pushed and fully rebuilt in a fresh remote clone.
The complete pipeline and Git-snapshot verification both return 0: all
54 generated, 26 optional and 27 raw evidence files match, all 28 tests pass,
and the checkout remains clean. Capture:
`scratch/fresh-9eaf74d-pipeline.log`. No compiler, ignored native executable,
solver dependency or installed game is required by these new replay commands.

## 2026-10-01: direct local-fragment pattern test

A known rank word induces a fixed output equality pattern independently of
entry card labels. The first emitted card ends at slot1, so its numeric rank
can be omitted under an arbitrary entry deck: virtual rank0 followed by an
eight-character fragment gives the exact canonical nine-output pattern.
That virtual rank does not assert the omitted character is a space. The
frozen target is E1 full[40:49]/body[39:48], rebuilt from raw and derived
transcriptions as [0,1,2,3,4,2,5,0,4]. No reset or common motif phrase is used.

The existing English CSV snapshot, all 3,706 separate records and duplicates,
two uppercase ASCII normalizations, literal backslash-n handling, all offsets
and the numeric map space0/A33..Z58 were frozen before counting. Letters-only
gives 61,511 offsets/39,775 distinct fragments; collapsed nonletter runs give
75,432 offsets/41,675 distinct fragments. Both match zero times. The independent
character-loop/absolute-ring audit imports no producer and verifies all counts,
metadata hashes and ordered-offset digests, with 415 additional entry controls.

The optional archive preserves exact original source/recipe/count bytes and
hashes, including both pre-count peer approvals. The standalone default
replay parses, hashes and checks those saved counts, rebuilds the public Eye
target, and verifies 200 randomized plus 2,736 tiny entry controls. A guarded
peer replay prohibits all game-path and local-scan calls and passes. Default
replay does not independently regenerate the corpus zero. The explicit
read-only local mode checks the same installation/version/CSV/WAK bindings,
regenerates only those two pools, matches every field and leaves the archive
unchanged. No source snippets, rank words, guessed phrase or key is exported.
This adds one optional audit, bringing the inventory to 54 generated and
27 optional artifacts; the all-nine solve remains active.

The complete 54-generated/27-optional pipeline returns 0, verifies all 108
raw/generated/optional files and passes all 28 existing tests. Capture:
`scratch/checkpoint-localgram-pipeline.log`. Its new default replay requires
no installed game or corpus recount. No Eye plaintext or key was recovered.

## 2026-10-01: finite rank-map family and context checks

A separate frozen family sets space=0 and letter ordinal j to
(b+sign*j) mod83, requiring 27 distinct character ranks. It includes exactly
114 ordered maps (57 unordered codebooks), both orders for every support,
with no preemptive rank1/rank82 exclusion. The original two English pools,
all offsets and nine-output target remain fixed. All 9,285,300 distinct
map/fragment cases complete; an independent complete-deck implementation
imports no producer and matches every count, digest and candidate reference.
Letters give 3 map/fragment pairs at 4 offsets; spaces give 11 pairs across
10 maps at 16 offsets. These are 14 pairs and 20 occurrences, not 14
independent plaintext words. The original +33 map still yields zero.

The next separately frozen test retains all 20 occurrences and checks one
character on either side plus the fixed maximal source/E1 bounded context.
Right: 17 pass/3 fail. Left: 17 pass/2 fail/1 missing. Maximal: 1 pass/19 fail.
Every plan extends beyond its eight-character core. Independent literal
recount matches all 60 outcomes, exact first mismatches and boundary metadata.
The sole maximal pass uses minus_b70 and the biome_robobase record at offset0,
source[0,11) against E1 full[40,52). It adds only three right characters with
new distinct output classes and has no left source context. It establishes
local capacity only; it selects no intended text, source or global key.

## 2026-10-01: six-card partial-crib recovery calibration

A bidirectional exact token engine can root inside the public ciphertext
prefix tree. It infers reverse edge ranks from the parent card's required
post-event slot1, constrains the original child event's class, and stops at
the real common-first node with its physical first rank free. The 64 tiny
fixtures match all 2,432 directly enumerated relative keys and 41 surviving
cycles; independent absolute-slot controls also pass. A synthetic eight-rank
certificate [0,33,33,50,0,49,0,34] realizes the exact six-card local pattern.
It uses no game text. A new fixed seed8307102 plant preserves all nine
lengths, prefix branches and 191 equality columns. Only the first eight
ciphertexts, 122 training columns, Q and eight local ranks enter inference;
the key, remaining rank streams, seed and ninth are absent from that input.

Both independent reviews pass before the single fixed 100,000-node attempt.
It stops UNKNOWN: 32 maximum assigned cards, 161,691 processed edges (3,738
reverse), no terminal permutation or complete candidate. Public and private
evaluation arrays remain empty, and the private fixture is not read during
the run. The 8.595421-second telemetry is nonisolated. The attempt is retained
in scratch/adjacent_matched_crib/attempt.json, SHA256
6bb38590425f0244417d4988c7be515201d571631cc97aec76ecddda380cb41d.
This partially supervised recovery gate has not passed. No Eye key search
follows this result, and the all-nine solve remains active.

The stable map/context package passes its default and guarded no-game replay,
and the exact-source optional mode regenerates every row, offset reference
and context outcome without changing the archive. The full 54-generated /
28-optional pipeline returns 0, verifies all 109 evidence files and passes
all 28 tests. Capture: scratch/checkpoint-localfamily-pipeline.log. The
partially supervised calibration sources and attempt remain local scratch
evidence, outside this durable map/context artifact inventory.

## 2026-10-02: same-fixture partial-crib follow-up

The frozen interior return12 attempt stops UNKNOWN at100,000 nodes:
33 maximum assigned cards,115,806 edges,418 reverse edges, zero terminal
permutations and candidates. A common-first frame uses exactly the same727
post-crib domain masks, but starts at one assigned card. It also stops UNKNOWN
at100,000 nodes,32 maximum assigned cards and26,895 edges. Its1,268,200
return-domain reductions supply no key. Search-order changes and nonisolated
telemetry justify no speed comparison. Neither evaluates the private fixture.

A new exact QF_BV model links rank classes globally, fixes only the eight
public ranks, normalizes the common first card to slot0 and aliases emitted
successor coordinates. Complete tiny sets match1,216 literal cyclic keys
and17 survivors across32 fixtures, with207 physical-head message replays.
The one120,000-ms Z35.1.0 trial times out with no candidate. The same exported
formula, SHA256896ec9579639e6415e7819ff80f8b82bebf677fcb25e9ecf37f0decf28538ba8,
passes cvc51.4.1's16 SAT/16 UNSAT tiny cases and192 physical-head message
replays, then also times out at120,000 ms. No syntax conversion, package
installation or private-rank input occurs. All five matched eight-rank
attempts are preserved in an optional26-member archive. Default replay
verifies saved bytes/status and imports no solver; it does not recount the
timed UNKNOWN searches. The partially supervised recovery gate remains
unpassed, and no Eye inference follows these trials.

The pushed0f1ea3f checkpoint was fetched into the existing independent
remote clone and checked out there. Its new default family replay and
committed-blob verification pass all109 evidence files with a clean
checkout. This was not a complete fresh rebuild of0f1ea3f.

## 2026-10-02: exact normalized-alphabet return certificate

A whole-body normalization consequence narrows the already declared114
maps without key inference or source selection. After an emission, its
card sits at relative1. For a following nonrepeating rank a it moves to0
when a=0, otherwise84-a. Thus a two-gap ciphertext return requires00 or
a+b=84. Letters-only cannot contain0; collapsed-space text cannot contain00.
The SAME declared map and normalization must hold across the eight bodies.
West2 body[20,21,22]=[12,21,12] supplies the first witness. There are five
witnesses across the first eight; East1 alone has none. No common reset,
identical-plaintext motif assumption or ninth-message input is needed.

For each normalization,62 maps fail and52 remain. This excludes eight of
the14 local map/fragment pairs, at14 of20 offsets, under the global premise.
All three letters-only pairs fail. The six remaining collapsed-space pairs
are not keys or identified plaintext. Original plus_b33 remains possible.
The sole maximal local-context pass, candidate19/minus_b70, is globally
excluded because its ranks45..70 cannot sum to84 and would require repeated
spaces. Its previously verified local capacity result remains unchanged;
separate-message maps or unnormalized repeated spaces invalidate this bound.

The standalone stdlib producer verifies559,284 absolute-ring three-event
controls, all physical first heads at N3/5/11/83,6,724 relabeled pairs and512
normalization cases. An independent literal-deck audit imports no producer
and matches159,848 rank-pair cases, all228 map/policy rows, five raw witnesses
and20 preserved context records. The result SHA256 is
afb80c73a9b5021df67004f624cc6ab5075b818da3b0b71554be3a22ed48c7aa.
The all-nine goal remains active; no Eye key or plaintext is recovered.

The full55-generated/29-optional offline rebuild passes all28 tests and
111 raw/generated/optional byte checks. Initial PowerShell stderr
redirection incorrectly reports NativeCommandError on unittest's successful
stderr output, despite reaching the final all-passed line. A second run
captures stdout/stderr inside Python and explicitly returns child exit0.
Capture: scratch/checkpoint-normalization-python-pipeline.log; status:
scratch/checkpoint-normalization-python-status.json. No failed experiment
or test is suppressed.

## 2026-10-02: prospective24-symbol English prefix capacity

A separate frozen local scan tests every24-character offset in the SAME
3,706 English cells and both normalizations, under the52 maps remaining
after the global alphabet bound. The raw first-trio body[0,24) is shared
and has20 distinct output classes. The first source rank remains physically
free; only its23 tail actions determine the local equality pattern. This
test needs no known initial order, source-word selection or common reset.
Letters:30,255 offsets/26,555 distinct fragments. Spaces:41,560 offsets/
35,553 distinct fragments. All104 map/policy rows match zero times.

The recipe is frozen before match counting, SHA256
cc3394552aba044fc229a0c1d3b0aefa015bdb592ad68a37ce515a4a3b31117b.
Producer controls cover312 positive/negative fixtures and25,896 physical
first-head cases. An independent pre-count character-loop audit verifies
every source/normalization/offset digest and936 materialized deck controls.
A separate post-count deque implementation imports no producer and repeats
all3,229,616 distinct map/fragment cases; every row, count and empty
candidate list agrees. Result SHA256:
2115847aa06e044391e84608b0e87ab82c720e606c02a5cc23c9fba9488e0422.
The new prefix source, recipe and audits remain in scratch/adjacent_prefix24
and associated scratch scripts, outside the111-file durable inventory.
This excludes only this finite source/policy/map prefix pool, supplies no
general language or cipher exclusion, and recovers no Eye plaintext or key.

## 2026-10-02: fresh-checkout serialization correction

Checkpoint256d330 was pushed. Its independent remote checkout reproduces
every normalized-alphabet count but changes the order of two summary keys:
the Counter consumed an unordered set of deduplicated candidate pairs.
This changes the result bytes and fails snapshot verification. Sorting the
summary Counter fixes the producer. Eight separate PYTHONHASHSEED processes
give identical bytes, SHA256
9c21cc44e17486922e1ab733c1d17caeb87dec74d5e12238deda5c4fa616a2b2.
All228 map/policy rows, five witnesses,20 candidate implications and exact
counts remain unchanged; the independent literal audit still passes.
The completed English prefix experiment retains its original recipe and
bound input SHA256afb80c73a9b5021df67004f624cc6ab5075b818da3b0b71554be3a22ed48c7aa.
Those original bytes remain available in256d330; its frozen evidence is
not rewritten and the prefix experiment is not repeated.

## 2026-10-02: whole Finnish local prefix screen and full-body extension

The prospective Finnish prefix recipe is independently reviewed before its
single source count. It tests the raw shared first-trio24-output pattern
under four whole-archive policies, including paratext and boundary crossings.
Both native29-letter policies use all108 ordered maps; both folded26-letter
policies use all114 maps. No global alphabet pruning, common reset, source
word selection or motif plaintext equality is required for this local test.
Recipe SHA256:
7c9b97105dabf18b775b6bf8349f8670ead0c7916435873947d2f4ac0d1a20cc.

All444 rows over196,626,756 distinct map/fragment cases complete. Three
policies return zero; folded letters return one pair at one offset under
plus_b55, normalized offset94045, raw decoded-character span[116162,116191).
Assessment SHA256:
603e9f61d8baf544d053f70d4d767aea709e7b841d7449e16d41f2667e3e1211.
A separately frozen absolute-ring auditor repeats every case and matches
every row, matching gram hash, sorted index, normalized offset and origin
span. Auditor result SHA256:
0172f2d88bc9d5ce15b9ea18d2cfb5395ac84bc499d59a18365065cca7292709.
Both processes terminate with exit0; neither is a capped search or a timeout.

Every retained source occurrence is extended to the complete East1/West1/
East2 body length, without semantic selection or an adaptive extension cap.
The sole candidate fails at body index24 in all three streams: its first
extra output already disagrees. Independent materialized-deck replay agrees
with all complete pattern hashes. Result SHA256:
c51bb01dc69c74167834996a06e1e91dd7648a0298c54a44f348075c72a3573d.
The map ranks55..80 also admit no normalized two-gap return; raw West2's
[12,21,12] is a contradiction if the same map holds across the eight bodies.
This conditional global exclusion needs no common reset or equal motif
plaintext. Independent extension audit SHA256:
0b84b23a6622a9c1535dbffe6ebfd30889c1b1acc3d30efa97ab351b175b34c6.

The finite anthology/normalization/ordered-map prefix pool now has no full
first-trio excerpt explanation under the adjacent rule. This establishes no
general Finnish, source, cipher or arbitrary-key exclusion, and recovers no
Eye plaintext. The all-nine solution goal remains active.

The completed prefix archive preserves31 exact artifacts and548 captured
count rows. Its stdlib default executes no archived source, native program
or compiler and reads no installed game files. It replays saved count evidence
while regenerating the raw target, original228 conditional bound rows and
three complete Finnish candidate extensions. A root guard verifies these
read/import/AST boundaries. The full55-generated/30-optional rebuild returns
Python child exit0; all28 tests and112 raw/generated/optional byte checks
pass. Capture: scratch/checkpoint-prefix-capacity-pipeline.log.

Checkpointdd769e6 is pushed. The existing independent remote clone checks out
that exact revision, runs the new default prefix archive replay and verifies
all112 committed evidence hashes with a clean checkout. This checks the new
default and snapshot; it is not a full fresh-clone pipeline rebuild.

A bounded primary-source archaeology lane records Petri Purho's2011 checksum
update in notes/AUTHOR_OPERATION_LEADS.md. Both APIs default to32 output cells;
modulus94 is fixed. Indexed public matches expose declarations/implementations
but no Eye-facing selector or compatible caller. Literal default output
lengths0/32 match none of the Eye bodies. No adapted parameters, Eye scan,
source execution or external contact occurs. This finding supplies authored
background and closes only that literal default transfer; it selects no
Eye mechanism or plaintext.

## 2026-10-02: exact coupled return propagation

Two tracked cards retain their distinct relative positions through the same
rotate/swap update. The observed card determines whether the rank selects A,
B or neither. A forward/backward automaton computes exact local occurrence
supports; identities of other repeated labels remain relaxed. An independently
enumerated N5 ABXAB case separates this joint filter from the existing
single-return/two-gap fixedpoint, with zero complete keys among24 normalized
decks. No cipher change or source text is introduced.

The frozen first-eight recipe420d76d6622b33534aef19258bb6938a7cb578d68456c9ac5d32e22426c3d90f
declares the same five rank priors,914 independent event variables,898 two-gap
and414 unbounded single-return constraints, plus all34 interleaving paired
windows spanning at most12. Preparation runs no new paired Eye propagation.
Its280 exact fixtures match48,832 complete-deck cases, and the whole original
N83 planted procedure retains all914 true ranks. Independent prospective
review reproduces all five complete old baselines and the entire planted
fixedpoint, plus1,096 paired support cases and128 single-return controls.

The one real gate completes with exit0. Result SHA256:
7128067e782c50bf29000d391f434a6048d1890db15d238cb95f49f0eab14d44.
Contiguous27 was already rejected. Contiguous30 loses exactly rank0 at
West2 body73/full74, paired constraint25, category AB..A.B anchored at
body72/73/76/78. ASCII32, raw ASCII mod83 and unbounded priors gain no
new reduction. All four remain nonempty. An independently frozen set/scalar
implementation repeats every baseline, full schedule, unchanged application,
reduction and final mask with no producer imports. Audit SHA256:
958085cc4559132513e10b382f10af04ecdde411209a4ee0fad6203d5d52d072.

A source-free proof explains the sole removal whenever Q is contained in
0..M and2M<=N-3. After a first B rank0, A/B occupy0/1; two anonymous moves
leave A/B adjacent beyond the swap slots. Selecting A moves B to0; the next
anonymous rank moves B beyondM, contradicting its return. Independent literal
controls check4,424 tiny rank words and the q3=0 boundary. Generic numeric
counterexamples at the next maximum include consecutive zeros and do not
establish normalized-space sharpness.

A proposed literal-prefix-only followup is checked without running another
gate. All42 prefix classes/131 occurrences already have identical domains
in all four survivors; every local constraint uses a joined class at most
once. Two independent audits verify unchanged local mask tuples, including
all5,384 book/application inputs. Thus the existing unary occurrence-support
fixedpoint also remains fixed after those joins. Shared reset can still
matter to a global satisfying assignment or deck key; it supplies no extra
pruning under this propagation alone. No larger gap, additional alphabet,
key search cap, Eye plaintext or solution claim follows this weak result.

The durable paired archive preserves22 exact members. Its stdlib default
regenerates only the raw window selection, prefix-mask stability and tiny
literal controls:24 complete N5 keys,4,424 low-rank words and five generic
boundary positives. The complete real fixedpoint audit remains captured
evidence; full-size propagation and its owner's work counters are not
regenerated or independently recounted by the default. A root read/import/
AST guard and targeted28-test run pass. All prior55 generated and30 optional
artifact bytes remain unchanged. The inventory adds the31st optional archive
and its default command; all113 evidence hashes verify. The unchanged full
pipeline is not repeated for this archive-only integration. Capture:
scratch/checkpoint-paired-targeted-checks.log.

## Guarded single-return correlations, 2026-10-02

Independent structural work distinguishes the two-gap-only rank trie from
long return relations. The trie remains a forest after literal-prefix joins;
storing its binary relations alone adds no unary pruning. Long returns share
two rank variables with internal two-gap factors and can preserve different
correlations with identical unary supports. At N5, the nested pattern ABCBA
has A-return middle pairs {(2,2),(4,4)}, while B's two-gap return requires
{(2,4),(4,2)}. The old fixed point is nonempty, the existing interleaving-pair
selector adds nothing, yet all 24 normalized complete keys fail. A second
ABCDA example supplies a strict separation using a nonreturn guard.

The new tracked-position/previous-rank kernel keeps every observed internal
two-gap relation inside each of the existing 414 single-return factors.
There are 12,447 guards over 12,861 rank occurrences; 11,619 middle guards
are potentially informative beyond the tracked return. Existing 898 two-gap
constraints, 34 paired windows, four surviving priors and all 914 independent
first-eight rank variables stay fixed. No new reset, source, motif, prefix
equality or ninth-body input is added. OR prefix/suffix bitsets provide exact
supports without enumerating every position/previous-rank/rank edge.

The prospective owner controls pass 500 tiny fixtures / 21,469 literal words
and both 24-key separations. Two independent implementations verify 600
other fixtures / 25,028 words and 256 other fixtures / 17,636 words; the latter
also checks 24 conditional N83 supports. Both independently reconstruct the
entire synthetic procedure and retain all 914 true ranks, comparing every
application and final mask without supplying truth to inference. The frozen
recipe SHA256 is b78f09a067b1f865a43a94deb41d596fcc678593411989b278590574ca1070f3.

The sole real run starts at the saved paired fixed point and returns no new
reductions for any of the four survivors. Each completes one sweep. The
attempt SHA256 is 9c604fe8134d0f4f2c5fdcbb0a8903e0eb2ea4a519ffd080067433d756d625bd.
A post-verifier frozen before execution independently reconstructs every
one of the 5,384 changed/unchanged applications and final masks, plus the
already rejected English27 baseline skip. Its audit SHA256 is
f250ab627929463b33392828e08afae88e17f757b07b80c37bd1ee4571abbd33.
Owner work counters are not independently verified. No additional family,
key, plaintext or complete generating mechanism is recovered. Unchanged
masks also preserve the previous prefix-join no-unary-gain proof.

The durable guarded archive stores 17 new frozen members and resolves old
bindings through the exact paired archive. Default replay checks archived
bytes, ASTs, raw selection, summary and audit bindings; it recomputes only
the two cheap complete-deck separations. A root read/import/AST guard and
all 28 tests pass. All prior 55 generated and 31 optional bytes remain
unchanged. The inventory adds the 32nd optional archive and its default
command; the complete pipeline is not repeated for this targeted integration.
Capture: scratch/checkpoint-guarded-targeted-checks.log.

The written-video lane reads the actual public description and one supplied
comments page (20 viewers). No inspected creator comment or independently
authored Eye operation selector is found. The viewer-named Shiu Solitaire
paper remains background with its original 54-card/26-output constants; no
83-card adaptation or cipher scan follows. Further comments and narration
remain uninspected. See notes/VIDEO_WRITTEN_SOURCES.md for exact provenance
and the limits of this bounded audit.

## Guarded paired-return correlations, 2026-10-02

The same 34 paired windows now retain all 286 internal two-gap guards,
including 110 comparisons between anonymous endpoints. A bitset over two
tracked positions implements the exact rotation/swap permutation; one row
per previous rank retains guard correlations. This keeps the prior 898
two-gap and 414 guarded single-return factors and all 914 first-eight rank
variables. The starting domains, four surviving priors and constraint order
are frozen. No source, reset, prefix, motif or ninth-message input is added.

At N5, ABCDAEB passes the preceding unary fixed point. The guarded pair removes
rank0 at body event4. Complete enumeration checks 24 keys times 216 rank
words and retains the sole fully labeled valid path. Independent operator
controls cover all 571,787 N83 singleton state/rank maps and small complete
keys. Both whole-procedure synthetic implementations retain all 914 true
ranks and agree on every application and final mask without giving truth
to inference. Recipe SHA256:
4b7d862f2d4b2d7bce7f357ff090e0fcc4533ec9da903e313805ef9eafd666bb.

The sole actual run adds zero removals for every survivor, each after one
sweep. Attempt SHA256:
9386dfccef5db3bf508cce74453c29b1c551cc716008b5f0ac66aecb4ab2677e.
The verifier frozen beforehand independently reconstructs all 5,384
applications, unchanged applications included, every final mask and the old
English27 skip. Its postcheck SHA256:
41f716ba8a479b1759e2b1702d376d10cb5cc8b755e01aa9ccf80095bc0f58e1.
Owner work counters are not independently verified. This gate supplies no
additional family exclusion, key, plaintext or complete mechanism.

The durable archive preserves 15 new exact members and resolves 39 older
members through the two preceding archives. The default reads exactly four
inputs and executes no archived Python. It checks source/hash/audit bindings,
raw window selection and unchanged summaries, and regenerates the 5,184
literal tiny checks plus 495 small operator basis and 15 mixed controls.
Full N83 operator census and propagation remain captured evidence.

The root read/import/AST guard and all 28 tests pass. All prior 55 generated
and 32 optional artifact bytes remain unchanged. The inventory adds the
33rd optional archive and its default command. The complete pipeline is not
repeated for this integration. Capture:
scratch/checkpoint-guarded-pair-targeted-checks.log. The all-nine solve goal
remains active and unsolved.

## Seeded frontier calibration, 2026-10-02

The seeded filter starts from exact current positions of two already
emitted cards and the real processed parent rank. The frozen selector has
31 crossed-return windows and 108 frontier/window slots on the original
seed 8305102 plant. Complete tiny controls establish a strict joint removal
against both child lookahead and full seeded single-card unary propagation;
all valid literal keys remain supported. Source and prospective recipes
were frozen before either full-size trial.

Exactly one single and one joint trial consumed the same first-eight,
914-event/122-column plant, ASCII32 ranks, common-first convention and
100,000-node cap. Neither supplied key, plaintext or ninth ciphertext to
inference. Both return unknown at the node limit, with no candidate,
210,307 edges, maximum 51 assigned cards and zero extra token removals.
Single captured 243.353280 seconds; joint captured 200.126705 seconds.
These measurements do not establish a same-session comparison with the
older child-only baseline, which was not rerun.

Independent prospective controls and the single frozen postcheck pass.
The latter reconstructs public generation and configuration, but preserves
work counters and runtimes as producer telemetry; it does not reconstruct
every search application. No real Eye trial is admitted by these unknown
results. Future-class propagation and cache designs are separate prospective
work and are not part of this completed trial archive.

The durable archive preserves 43 exact members and the six-source prototype
closure. Default replay reads only its archive, checks hashes/ASTs/audit
bindings and recomputes 24 complete ABCAB keys, 18 suffix words and 15 binary
pairs. Archived Python, full-size traversal, operator census and recorded
runtimes are not executed or regenerated. The root read/import/AST guard
and all 28 tests pass. All prior 55 generated and 33 optional bytes remain
unchanged. The inventory now records 55 generated and 34 optional artifacts;
the complete pipeline was not repeated. Capture:
scratch/checkpoint-seeded-frontier-targeted-checks.log.

A bounded refresh of the previously inspected primary repositories finds
the same authored heads and no verified all-nine decoder in the inspected
files. Exact provenance and scope are in notes/MECHANISM_SOURCES.md. This
does not cover uninspected repositories, private chats or spoken video
content. The all-nine solve goal remains active and unsolved.

## Global future supports and bounded cache, 2026-10-02

The next frozen design retains all seeded suffix supports, intersects every
occurrence belonging to a global rank class, propagates those copied domains
and rebuilds exposed token constraints to a fixed point. First-event support
uses the union of retained candidate ranks. A future singleton is not an
emission or an observed used rank. Eight complete tiny cached/uncached
traversals preserve the exact full key sets and non-cache outputs.
Independent controls check literal keys, occurrence supports, alias grouping
and a complete-keyed immutable LRU cache. Trial capacity is fixed at 4,096.

The original seed 8305102, first-eight 914 events, 122 suffix columns, ASCII32
rank set, normalization and 100,000 total nodes remain fixed. The prospective
driver audit passes before execution. Root admission verifies 35 exact file
bindings and the independent post-source/freeze. Those post files are frozen
before started/result records exist. Inference receives no key, numeric
plaintext or ninth ciphertext. Exactly one cached-global-joint trial exits 0.

It returns unknown at the node limit, with no candidate, 140,773 processed
edges and at most 30 assigned cards. Captured work includes 465,251 rank-value
removals and 3,175 exposed-token removals across branch-owned copies, rather
than distinct values removed from one global initial-domain system. The cache
reports 93,934 requests, 91,906 hits, 2,028 misses and no evictions. Elapsed
time is 51.489532 seconds. Globally carried masks can change descendant MRV
choices, so the prior maximum 51 cards and 210,307 edges do not measure an
equivalent traversal or coverage. No child-only, uncached or global-single
full-size rerun is performed.

The frozen postcheck runs exactly once, exit 0 PASS, with audit SHA256
b5bea0de33828122669c04b63b74d3420e652029671f3b82fd203346dce7660e.
It independently checks public generation, configuration, source bindings,
stop metadata and withholding, plus shape/group arithmetic for 20 saved
support captures. It does not reconstruct support kernels, every application,
queue/cache/search counters or timing. The ninth has 113 events, with 93
beyond its longest shared training prefix. There is no candidate to validate
against it; the full-size key/heldout gate remains unpassed.

The durable archive resolves 26 new exact members and 43 from the preceding
seeded-frontier archive. Default replay reads only these two archives, checks
hashes, ASTs, configuration and captured summaries, and recomputes one fixed
18-word candidate-union/alias/cache-value control. It executes no archived
Python and repeats no saved tiny traversal, cache-request suite, N83 inference
or timing. The future-rank branching design is a separate prospective lane
outside this completed trial's frozen evidence. No Eye inference or new model
exclusion follows; all nine messages remain unsolved.

Root's read/import/AST guard passes with exactly two archive reads. Archived
Python is rejected by content hash or filename unless compiled only to AST;
archived module imports and solver/subprocess imports are blocked. All 28
tests pass, and every prior 55 generated and 34 optional artifact keeps its
exact bytes. The inventory adds the 35th optional archive and its default
command. The complete pipeline is not repeated for this integration.
Capture: scratch/checkpoint-global-seeded-targeted-checks.log.

## Hybrid future-rank branching, 2026-10-02

The frozen hybrid selector compares the unchanged selected card's retained
token count with supported nonsingleton future classes in currently active
seeded-joint suffixes. It excludes the normalized virtual first class and
every real ready frontier class, and chooses a rank only on a strict smaller
domain; ties retain card selection. Future children copy all branch state,
narrow one class and consume one node before propagation. They do not move
the physical deck, assign a card or update emitted-rank support.

Four existing tiny complete traversals preserve the saved literal key sets,
but all have zero production rank decisions. A direct branch-helper partition
control proves disjoint complete-key support under copied narrowed domains;
it does not exercise a production recursive rank subtree. Independent audits
check all captured tiny selector/support contexts and the eleven-source
full-size adapter closure. The source and constructor are frozen before the
prospective post-verifier, which is itself frozen before any run record.

Root verifies 58 exact bindings and admits exactly one original seed 8305102
trial, first-eight 914 events / 122 suffix columns, N83, ASCII32 ranks, normalization,
cache 4096 and one shared 100,000-node cap. Key, plaintext and ninth ciphertext
are absent from inference. Session 3731 exits 0 and returns UNKNOWN at the cap,
with zero candidates, 132,106 edges and at most 29 assigned cards. Captured work
includes 6,600 future decisions, 22,855 rank children, 1,129,261 rank-value
removals, 54,722 token removals, 87,663 cache requests / 83,196 hits / 4,467
misses / 371 evictions.
These are cumulative branch-work counters; elapsed 74.07008660002612 seconds
is telemetry and the old searches are not repeated for comparison.

Exactly one frozen postcheck exits 0 PASS, SHA256
e90d4fc2ba616375c770dd74e2e6cf831594ba12f3486e85ca9938639a5a5cba.
It reconstructs public generation, static constructor metadata, source and
configuration bindings, stop/withholding records and twenty conditional
selector snapshots. It does not recount the whole search or runtime. The
wholly withheld ninth still has 113 events / 93 beyond its longest shared prefix;
no candidate exists to validate. The full-size recovery gate stays unpassed,
and no real Eye inference or model exclusion follows.

The durable archive retains 32 new/bridged exact members and resolves 26
members from optional35. Default replay reads exactly these two archives,
checks the eleven-source AST closure and frozen evidence/metadata, and
literally decodes eleven saved tiny keys plus four direct partition keys.
It enumerates no keys and repeats no traversal, selector, cache control,
support kernel, constructor or calibration. Earlier archive files remain
unchanged.

Root's read/import/content-hash/AST guard passes, as do all 28 tests. Every
prior 55 generated and 35 optional artifact retains its exact bytes. The
inventory adds optional36 and its default command; the full pipeline is not
repeated. Capture: scratch/checkpoint-hybrid-rank-targeted-checks.log. The
all-nine solve remains active and unsolved.

## Held-out Finnish model and public language beam, 2026-10-02

The read-only language design is frozen before implementation. The archived
Gutenberg 45046 corpus is parsed into 50 numbered stories, with title/contents,
license, decimal headings and story 40's Roman section headings excluded.
The source/parser/normalization/split/model formula is frozen before counting:
40 train / 5 dev / 5 calibration by story-ID residue. Folded uppercase letters/spaces use
rank 0 and 33-58; predictive context length 3, unigram alpha 1/2 and recursive
suffix interpolation lambda 5 stay fixed. The five calibration stories
contribute only raw boundary/hash metadata at model-preparation time.

Independent preparation matches 398,974 training units / 467 paragraphs / all 3,138
integer rows, exact positive / sum 1 probabilities, the hand AB/A toy and the
development score. The latter checks correctness without selecting a model.
The beam source and controls are then frozen before 216 tiny literal-key and
696 transition checks. All five complete key sets, 79 saved advances and six
bounded controls pass an independent source/record audit. These establish
small hard-filter/scoring correctness, not 83-card capacity. Early root BOS
likelihood ties can discard truth at width 64; this limitation is recorded
before calibration selection.

The precommitted selection marker 8305113 chooses nine nonoverlapping unique
held-out paragraph prefixes; key seed 8305114 generates one full initial order.
The source/solver/worker/preflight are frozen before any calibration
normalization. An independent fixture precheck passes before the single
preparation, whose 25 eligible paragraphs yield all 83 observed training labels.
The new input uses 914 first-eight events / 909 trie edges, without imposing the
Eye copied-prefix graph or 122 motif columns. The wholly withheld ninth has 113
events. No resampling, source fitting or model/beam tuning occurs.

The prospective post-verifier/source manifest is frozen before any run record.
Root checks 26 exact bindings and admits one public-input trial at 12:50:30 UTC,
width 64/100,000 generated children/no time cap/full head preserved. The worker
loads only public/configuration/code/model bytes and passes seven public
values plus integer counts to pure inference; generator/raw/private paths,
seeds, key, plaintext and ninth ciphertext are not inference inputs.

The sole command exits 0 synchronously (chunk 9a76f2), returning UNKNOWN,
empty_after_beam_truncation, with no candidate. Captured work is 40,491
children = 40,270 unseen-card + 221 assigned-card attempts, 35 completed edges,
38,323 beam discards and zero terminal permutations. Captured elapsed is
0.5506067000096664 seconds. The result hash is
67ef975efe261bf8b3e76457f7a6ce21a78f2aae80e30f88268ab45281c36a8d.

Exactly one frozen postcheck exits 0 PASS, SHA256
52bd7671adda95e44bea7d57259c10192268bef68d275583983787706d43b414.
It rebuilds the public trie/schedule and checks frozen configuration,
withholding, conservative stop and record arithmetic; full search counters
and runtime remain telemetry. The candidate None path never reads private,
ninth or raw corpus bytes. No exact-key/head, training-plaintext or full 113
ninth validation is performed, so the new language gate remains unpassed.
The historical random-Q gate remains separately unpassed in every outcome.
All Eye messages remain unresolved; this trial admits no actual Eye inference
and excludes no cipher or language.

Optional37 preserves 32 exact-byte model/source/control/protocol/fixture/public
input/trial/audit/admission/terminal members. Its singleton default reads only
the archive and parses captured Python to AST without execution. It checks
stored hashes, bindings, configuration and UNKNOWN metadata, and recomputes
only the fixed AB/A rational toy. Training, development scoring, calibration
normalization/selection, key/fixture generation, tiny enumeration, beam
inference and timing are not regenerated.

Raw/private bytes are omitted; their hashes remain explicit commitments.
The known raw repository snapshot and deterministic source/protocol/seeds
could reconstruct the fixture in principle, while this default does not.
The recorded postcheck's unknown path performs no private/ninth literal
validation. Root's read/import/content-hash/AST guard and all 28 tests pass,
with every prior 55 generated and 36 optional byte unchanged. The inventory
adds optional37 and its default command; the full pipeline is not repeated.
Capture: scratch/checkpoint-language-targeted-checks.log. The solve goal
remains active and incomplete.

## Fixed four-position traversal comparison, 2026-10-02

The new schedule design and implementation are frozen before their tiny
controls. Each canonical message takes four path positions per turn;
already processed shared nodes consume quota without emission, scoring,
layer advancement or refill. Every unique node appears once after its
parent. BlockBeam overrides only its constructor; physical transition,
exposed-card checks, score weighting, full continuation deduplication,
per-edge width truncation and child accounting remain inherited unchanged.

Independent controls enumerate all 216 literal physical keys and reproduce
18/12/72/18/0 complete survivors, including unseen tails and different heads.
All 120 valid candidates match complete score-factor multisets and fixed
score tolerance; 79 captured advances, six hand resource controls and the
fixed deduplication records pass. The copied-prefix turn consumes four
positions with three skips and one appended node. Neither source owner nor
peer reruns the original BFS controls or any full-size search during preparation.
The independent audit is
599206979adbbd8ca7b5d850950610d85943dc123ef882b060fcf3a49617eb94.

Root freezes a separate worker/recipe and prospective post verifier before
admission. Its exact three-source closure and 39 current bindings preserve
the old model, public fixture, codebook, reset/head freedom, width 64 and
100,000 generated-child limit. This is a comparison on the already consumed
fixture after the BFS result was known, expressly not a fresh blind calibration.
No new target, seed, sampling, model training or original inference occurs.

The sole new command exits 0 synchronously (chunk ca8046), returning UNKNOWN,
empty_after_beam_truncation, with no complete candidate. Captured work is
34,857 children = 34,665 unseen-card + 192 assigned-card attempts,
103 assigned-rank/exposed failures, 32,974 beam discards, 30 completed edges,
maximum 1,679 survivors before truncation and 38,252 generated occurrence
score terms. Elapsed 0.6081156999571249 seconds is captured telemetry.
Result SHA256:
cf980870aebc51d216bf5e44eddadae3df6790f9db2b3bab5c904966a40ef233.

Exactly one frozen post verification exits 0 PASS (chunk 6a64ff), SHA256
a4e2e115632d594d09853fe97922fe2d8777f9317cab1ffe1bfb001040384c0f.
It checks the independent public topology, path-position schedule, turns,
bindings, candidate absence and accounting shape; it does not reconstruct
the whole full-size physical advance/dedup/truncation trace or counters/time.
UNKNOWN opens no private key, plaintext, raw corpus or ninth ciphertext.
Thirty versus the original 35 edges is not equivalent coverage or a benefit
claim because the schedule changes intermediate contexts and retained states.
The original BFS and historical random-Q gates remain unpassed, the new
comparison recovers no key, and no actual Eye inference runs. All nine Eye
messages remain unsolved; the full-solve goal stays active.

Optional38 preserves 16 new exact evidence members and resolves 32 prior
members through the unchanged optional37 archive, without duplicating its
payload. Default replay reads exactly two archives and verifies byte hashes,
AST-only source closure, configurations, captured audits and UNKNOWN records.
Its only regenerated operation is the fixed schedule from retained public
paths. It executes no captured Python, trie constructor, physical inference,
model preparation, target generation, private decoding or telemetry replay.

Root's file-read/import/content-hash/AST guard passes and all 28 tests pass.
Every prior 55 generated and 37 optional artifact retains its exact bytes.
The inventory adds optional38 and its default command; the complete pipeline
is not repeated. Capture: scratch/checkpoint-language-block-targeted-checks.log.

## Integer language bound and bestfirst comparison, 2026-10-02

Separate frozen stages construct a pure S64 floor-cost kernel, a full saved
integer machine/unconditional suffix table, and a bestfirst physical engine.
The kernel uses exact Fraction probabilities and integer power/bit comparisons;
it never equates quantized cost with rational MAP or old binary64 ordering.
Independent small checks reconstruct 7,290 declared word rows. One full-model
compiler and one frozen independent audit pass all 84,726 saved arcs and
429,906 suffix cells. The table hash is
522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9;
the full audit is
e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3.

The engine bounds incurred occurrence-weighted cost with one unrestricted
suffix value per message at its actual history. It preserves full initial
head freedom, exact deck transitions and full continuation identity. Lowest
cost deduplication/reopening and stale-before-goal source ordering are fixed
before controls. First fully bijective nonstale popped key selection concerns
only the integer objective under no cap loss. Every attempted child or tail
permutation consumes budget; a mid-parent cap gives UNKNOWN even with queued
goals. Heap diagnostics are limited to fixed captures, not retained per child.

The sole tiny suite and independently frozen saved-output audit pass all 216
literal keys, survivor counts18/12/72/18/0, and 415 physical state-bound checks.
Eight saved cap cases and fixed synthetic reopen/dedup/stale-prefix captures
are checked; no runtime stale-goal activation or whole queue/counter replay
is claimed. Tiny audit:
8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa.

Root source review, worker recipe and prospective postcheck are fixed before
admission. The sole public command exits0 synchronously, chunk56aa96, using
the same consumed Finnish fixture, same model/codebook/resets/head freedom
and100000-child cap. There is no width/time limit, model retraining, fixture
resampling, old beam rerun or actual Eye search. Result is UNKNOWN,
generated_child_limit_mid_observed_parent, no candidate. Captured work is
100000 valid unseen-card children,4396 heap pops/observed expansions,
maximum popped layer6,95605 pending entries and100001 best-cost identities.
Total5.229765299940482seconds and inference5.065705799963325seconds are
telemetry. Result:
7485f82125b275f31148de8c2c16d20860cf7bd39b3528c6951544dfb58fb239.

Exactly one independently frozen postcheck exits0 PASS, chunkb96a2c,
a10ba87c39d96eac05dff47ca1d88d4b8508c2444f7a1e72b93fdf5aad586ab0.
It checks public topology/progress, exact bindings/configuration and saved
accounting/capture shapes. It reconstructs no full heap/order/work/time trace.
No candidate means no public literal candidate or conditional private/ninth
validation. Private truth, raw corpus/count inputs and the entire113-event
ninth message remain outside trial/postcheck. Both recovery gates are unmet;
the full-solve goal remains active and all nine Eye messages unsolved.

Optional39 retains65 new exact UTF8 members and resolves48 inherited members
through unchanged optional37/38. Root and independent source reviews check
all member pins and named binding maps before the sole exclusive archive
build, exit0/chunk477f6a. Archive20886096bytes, SHA
33a8c85b0ad9d9b5d5a8afdcebe6821662ce7e3f0e23fb98b12d140f7b0fe571.
The reviewed validator changes only its own archive pin. Its default reads
exactly3archives and checks byte/AST/configuration/proof/result provenance;
large table/control/public/count JSON remains opaque. It imports or executes
no captured source and repeats no experiment, numerical proof or telemetry.

The first root guard invocation used an incorrect validator hash and stopped
at the hash preflight before default/tests/inventory work. Corrected invocation
passes the exact-read/import/captured-source-AST/opaque-JSON guard and all28
existing tests, exit0/chunkd6d6e9. Every prior55 generated and38 optional
artifact retains its exact bytes. The inventory adds optional39 and its
default command; the complete pipeline is not repeated. Capture:
scratch/checkpoint-language-bestfirst-targeted-checks.log.

## 2026-10-02: native suffix-bound kernel

The dynamic relaxation tracks one designated card through each pre-action
observation and deck action. Actual prefix history, deck position and progress
select processed suffix costs; unprocessed messages sharing a root label sum
costs before minimizing over unused initial slots. This bound dominates the
unrestricted language suffix bound, with admissibility and consistency.

The first native build preflight rejected a 65-character readobj digest before
its construction marker or any compiler call. The rejected source/admission
cohort is preserved. Only that digest and its dependent builder pin changed
before fresh review and the sole successful build. The tiny controls and
independent saved-output audit pass all4226 cells,216 complete keys,1218
valid-key prefix states and58 checker calls. No full-size table, physical
BestFirst recovery or Eye solution is established. Audit SHA:
e9491b108eb38467749bfa0b076275c6af4823fefa542bbf51c269d264cb1c23.

The sole byte archive construction exits0/chunk0b8cd6, retaining57 local
members (53UTF8 and4 base64 native byte payloads) and113 inherited members.
Archive5300177bytes, SHA:
1e75d691dada9c5ed73b232440fe07a10e2b25ed0c0fc02995bbcdfdfecfc0ea.
The default checks exactly4 pinned archives for bytes, AST syntax and small
provenance. It loads/writes no native payload, imports no captured source,
and parses no protected numerical body. Root guard and all28 existing tests
pass, exit0/chunk836ade. All55 generated and39 prior optional artifact bytes
remain unchanged. Inventory adds optional40; the full pipeline is not rerun.
All nine Eye messages remain unsolved, and the full-solve goal stays active.

## 2026-10-02: tiny physical suffix BestFirst integration

Root and independent source/AST reviews precede metadata freezes and separate
run admission. The sole fixed tiny controls exit0/chunk185aed; resultSHA:
445583bd7ff82a1d3668d960613e962331e16fd07976e84f85417c5667b5ff11.
The frozen independent saved-output audit exits0/chunkc6d2d3; auditSHA:
fbef3b38ef6846e59dae8379832ae75ab30c949d0d07c9c0501513c363e064d0.
All216 literal keys agree, with valid18/12/72/18/0 and integer C_d minima
715/939/1330/66/none. Actual-state/query reconstruction checks396 physical
full-case and46 cap captures;27 synthetic queue captures remain separate.
Nine cap cases pass, including queued-goal UNKNOWN and exact-boundary goal
popping. The proof does not reconstruct the uncaptured whole heap or runtime,
and inherits F/U/cost proofs without rerunning the kernel or old controls.
Full-size capacity and actual Eye inference remain untested.

Root source review admits one byte archive construction, exit0/chunk518266:
3218057bytes,18local+170inherited=188 resolved members. ArchiveSHA:
edd88f8863afba417477eb2a570eace31986f243ddc8f45bc555ab5c756417de.
The guarded default and all28 existing tests pass, exit0/chunk068aa8.
Exactly5archives are read; all inheritedJSON and current controls remain
opaque; captured owners/native/numerical/physical proofs do not execute.
All55 generated and40 preceding optional artifacts retain their hashes.
The inventory adds optional41 and its default command, without a full
pipeline rerun. All nine Eye messages remain unsolved; full-solve staysactive.
