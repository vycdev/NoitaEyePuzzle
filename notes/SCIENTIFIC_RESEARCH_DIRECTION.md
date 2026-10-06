# Scientific direction: language, historical texts and cipher structure

Updated 2026-10-06 following the user's request to broaden the investigation.

## Maintain a decision tree, not a single favored solution

The [offline research map](../research-map.html) organizes the investigation by
required cryptographic properties. Its [versioned ledger](../data/research-map.json)
is the progress index. For each new experiment, update or add its precise
node: hypothesis and premises, distinguishing rule, result, evidence paths,
limits, and next discriminating test. Keep broad parent routes open when only
a bounded variant fails. A changed premise creates a new variant rather than
silently overwriting a previous result. Do not turn a cap into an exclusion,
or a synthetic recovery into evidence of an Eye decoding.

The map now shows each selected node's full rule path, navigation to its child
tests, and explicit connections between related branches. A route-coverage
overview makes it easier to compare where work is concentrated. Neither its
counts nor its shortlist ranks the probability of a solution.

Child choices now include their rules before navigation. Status-specific
guidance distinguishes continuing an open branch, improving an inconclusive
test, and closing only an excluded variant. The latest saved checkpoint is
visible above the tree; it is not a live worker monitor. A notice appears when
filters hide the selected branch without changing its details.
The main forks now have explicit entry conditions: when to investigate a
stationary map, changing state, rearrangement, arithmetic rule, grammar, or
content interpretation. Child transitions and rule paths display these
conditions. They select a hypothesis for testing rather than assert that its
parent passed; remaining children explicitly request testing their additional
rule. This distinction also permits mechanisms that combine several routes.

The latest [complete-partition review](../results/partition_rotor_checkpoint_v1/REVIEW_RESULT.json)
narrows the depth-one recency branch to at most **24 observed plaintext
classes**. Independent implementations agree on all 95,367 candidate pools
of sizes one through three. A valid partition block must leave a legal
complement; the remaining 61 candidates have exact packing weight 15,
certified by matching lower and upper witnesses. This is a necessary bound on
used classes, not a language identification or a feasible 24-class key.
The invalid producer maximum-size summary is preserved with a withdrawal;
the independent verdict census and certificate support the published bound.

The [decoder gate](../results/decoder_gate_review_v1/review.json) also checks
the search strategy. Corrected physical constraints are necessary, but feasible
single-label moves can trap a one-pool start. Known batch splits prove abstract
connectivity; discovering them and recovering complete text remain open.
The [rotor correction](../results/periodic_rotor_gate_v3/RECEIPT.md) supplies a
separate model distinction: a valid two-symbol rotating-output encoder can
create a triangle in the aggregate phase-support graph. A static decoder-map
coloring test therefore cannot reject that encoder. This synthetic counterexample
does not reopen periods already excluded by their valid support bounds.

In parallel, [observable-key controls](../results/observable_reset_gate_v1/result.json)
correct the interpretation of the natural-text register calibration. Unused
key identities cannot be inferred from fixed targets that never emit them.
A [fresh known-key encoding](../results/observable_reset_replay_v1/COMPLETION.json)
now saves and exactly replays both 914-event targets, using 22 English and
19 Finnish identities. This establishes encoder feasibility and complete
literal replay, not unknown-key recovery or Eye decoding. The previous
six Eye language trials remain inconclusive. A bounded six-query review of
public researcher sources selected no new finite encoding rule; it is not
an exhaustive source census or evidence that other routes are unpromising.

The [cyclic-pool branch](../research-map.html#cyclic-homophone-pools) adds a
plaintext-independent test. If symbols take turns representing a character,
every pair in its pool must alternate after all other symbols are removed.
The first-eight graph has only 10 compatible pairs out of 3,403. A set of 78
mutually incompatible labels requires at least 78 plaintext classes, excluding
only models with at most 77 cyclic pools. Orders and phases may differ by
body; pool membership and one-step advancement are fixed. This does not use
the earlier guessed motif equalities. See [the model and witnesses](HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound).

The separate [variable-string capacity check](../results/variable_unit_next_constraint_review_v1/review.json)
is sound and preserves 180 tiny outcomes and three full-size synthetic
witnesses, but their node counts are unchanged. It supplies no demonstrated
speedup and does not justify repeating the previous capped Eye/source menu.
The [bounded primary-source refresh](../results/primary_mechanism_refresh_v2/report.json)
also supplies no verified all-nine decoder in the inspected material; it is
not a comprehensive search of public or private research.

Two broader alternatives now have independent finite checks. The
[shuffled-pool branch](../research-map.html#shuffled-homophone-pools) permits
arbitrary reshuffling after every pool exhaustion, rather than one fixed
cycle order. It requires at least 33 pools, with all 3,403 graph pairs compared
and all 528 selected witnesses independently replayed. If at most q globally
designated non-pool labels leave ordinary pool state unchanged, deleting them
from the certificate gives the additional necessary rule K + q >= 33 for K
ordinary pools. State-changing opcodes require a different model. The old
high-coverage language controls use shuffled bags, so their generating rule
should not be treated as a structural match to the Eye input merely because
their unknown-key recovery succeeds.

The [body-specific framing branch](../research-map.html#body-local-fractionation-small-codebook)
lets each body independently select an input-trigram digit-slot permutation,
whole-digit direction and reset period. All 10,968 support counts and complete
ordered-vector hashes agree between implementations. The minimum supports
are 56,56,61,55,67,65,61,63, so a shared codebook needs at least 67 triples.
The tested at-most-30 injective codebook is excluded; no larger codebook or
plaintext has been recovered. Both studies reuse the first eight bodies and
omit initial markers. They do not explain the ninth message.

The [bounded historical review](../results/historical_rule_next_v1/review.json)
found an archival mixed letter/syllable/word nomenclator, but selected no new
finite Eye-facing transformation from it. This does not prohibit a clearly
declared mathematical or language hypothesis without historical provenance;
the next test still needs a fixed rule and a discriminating prediction.

An independently checked
[all-occupant moment bound](../results/hold_global_matching_design_v1/attempt_03/review.json)
strengthens two full-size physical plants from 20 to 22 and 23, below their
known support 27. A [common-prefix equivalence](../results/hold_common_prefix_normalization_v1/DESIGN.md)
may replace all unknown initial holds with one known suffix hold, provided
every body shares its first output. The subsequent
[first-eight screen](HOLD_ASSIGNMENT_PAIR_BOUND.md) verifies that condition
and independently establishes support at least 24. Both implementations agree
on all 82 frame-time sets, eight frame sequences and 42,496 cycle-table cells.
This excludes support at most 23 in the common-reset fixed-hold model; 27 remains
open. That relaxed minimizing partition can reuse fillers between cycles.
The subsequent [length-group implementation](../scripts/hold_length_group_bound.py)
processes every length once, grouping all cycles of that length so their fillers
must be distinct. Exact tiny controls and two physical 83-card plants pass;
the [independent first-eight comparison](../results/hold_length_group_actual_independent_v1/attempt_05/comparison/attempt_02/comparison.json)
raises the bound from 24 to **25**, excluding supports of at most 24 only within
the declared model. All 82 time sets, 20,992 individual-table cells, 96,512
group-table cells and the grouped partition agree. This audit did not retain
independent per-body frame sequences or a baseline path, so those are not
claimed as compared. The minimizing relaxed path uses five 2-cycles, a 35-cycle
and a 37-cycle, at costs 9+8+8. Fillers may still be reused between different
lengths; this is the remaining weakness. Support 27 remains open, and no key
or content follows. The old bypassable group program remains deferred in its
own node rather than having its failed global design overwritten.
The competing
[single-residue incidence bound](../results/hold_all_label_incidence_design_v1/DESIGN.md)
is analytically capped at 19 by the input dimensions, below the established 20,
so it is deferred without another Eye run.

The [dynamic wheel-reading review](../results/wheel_reading_spec_review_v1/review.json)
records the missing transition, reset and output rules. It remains distinct
from static additive wheels, Bacon classifications and turtle closure tests;
none of those exclusions automatically transfers to this proposal.

A separate empirical route now allows exactly one shared ciphertext label to
emit the empty string, while every other label emits one fixed character.
This changes output length and was outside the prior one-character and COPY
searches. The [corrected tiny controls](../results/homophonic_null_corrected_controls_v1/COMPLETION.json)
recover the full planted key/window witness and uniquely identify null label
7, with two source-position witnesses. The matcher agrees with a separate
exhaustive character-key oracle on 250 fixed-seed cases and three provable
negatives. Original misdesigned fixtures and unfinished worker repairs remain
preserved; they supply no successful calibration claim. These tiny controls
have now been followed by a separate
[full-size natural-text calibration](../results/homophonic_null_natural_v1/attempt_06/COMPLETION.json).
Two fixed English/Finnish plants each contain 914 events, all 83 labels,
96 nulls and 818 emitted characters. The indexed matcher receives ciphertext
and the whole normalized source without the key, null identity or offsets;
each run returns exactly the planted complete witness and unique null label
82. Runs complete in 0.328 and 0.203 seconds within their frozen limits.
An [independent saved-output audit](../results/homophonic_null_natural_review_v1/attempt_06_result_review.json)
re-encodes all sixteen bodies from the recorded windows and keys. This checks
the saved witnesses, without rerunning the full-corpus search. Earlier path,
bitmap and metadata preflight failures remain preserved. A premature hash
read of the public sources is explicitly disclosed as an ordering deviation;
the calibration is exploratory, not blind or fully preregistered.

The subsequent [one-null source screen](../scripts/homophonic_null_source_screen.py)
uses fresh markers and the literal input hash from the brief. Its four fixed
cases cover both selected Kalevala snapshots and forward/reversed ciphertext,
with NFC-uppercase-NFC letters-only normalization. The runner has new dynamic
length controls, including a repeated-label gap of 136 and the final source
offset; it does not reuse the calibration's fixed 114-gap horizon. All four
actual cases exhaust the observed null candidates without a witness or cap.
An [independent implementation and comparison](../results/homophonic_null_screen_independent_v1/COMPARISON_RESULT_FINAL.json)
reproduce the empty witness sets and matching input/source byte identities,
normalized lengths, body dimensions and model settings. The producer records
83 local rejection diagnostics per case; each already fails on the first
body. The independent outputs do not retain per-null counts or a normalized
content digest, so those were not compared. The result closes only the named
complete-window/source/normalization/one-null combinations. Other sources,
spaces, different operators and unknown-text language models remain open.

## A separate 25-cell permutation model

The bounded primary-source refresh initially inspected only a repository log.
Opening the actual [2024 Aki implementation](https://git.ignore.pl/noita-eyes/commit/?id=2eee005702d1be7e0391399f203cdbd9d7d5a42a)
revealed a concrete model, so the initial no-new-rule finding is corrected by
the [supplement](../results/eye_primary_followup_v1/automaton_supplement.json).
Five eye values select five fixed permutations of 25 cells. Three updates
precede each output; the tap cycles through cells 3,19,3. The same-commit
[reading helper](https://git.ignore.pl/noita-eyes/tree/reading.lua?id=2eee005702d1be7e0391399f203cdbd9d7d5a42a)
confirms consecutive triples and one-based trigram indexing. This is a
researcher's specified construction, not authenticated developer provenance.

An [independent source review](../results/aki_25cell_review_v1/attempt_02/review.json)
confirms the reduction: carrying original register identities through the
permutations gives an output label tape independent of initial symbols. A
distinct-symbol reset then supplies an injective, stationary map of those
identities. Initial symbols can be tested without guessing a literal key.
Separate resets imply separate maps; successful independent maps would not
establish a common key. Unknown omitted-marker effects motivate allowing all
three tap phases and arbitrary distinct reset contents per body in a source
screen. Those allowances are a necessary relaxation for rejecting the source
model, not a claimed account of the markers.

The source calls this automaton **simplified**, and its displayed register has
rows of 9, 7 and 9 cells. The earlier 5-by-5 description is corrected in a
[preserved scope note](../results/eye_primary_followup_v1/automaton_scope_correction.json).
The index permutations are unchanged; these tests say nothing about other
register sizes or a broader proposed mechanism.

Two separate exact matchers pass direct-oracle controls and recover every
planted window in separate 800,000-character synthetic benchmarks. The frozen
actual menu then tests the two named Kalevala snapshots with letters-only and
collapsed-space normalization. Each of eight bodies may choose its own
distinct-symbol reset and any of three tap phases. The
[independent comparison](../results/aki_25cell_independent_screen_v1/attempt_03/ROOT_COMPARISON.json)
agrees on all 96 register tapes, phase statuses, match sets and offset counts:
**zero matches across 57,521,904 eligible offsets**, with no caps. Source/input
byte identities, normalized lengths, dimensions and settings also match.
The producer did not retain normalized-content hashes, so those are not claimed
as compared. Failed pre-input attempts and an unused earlier wrapper protocol
remain preserved. These results close only the four explicit source variants;
they do not decode unknown text, establish a reset key, or explain the ninth
message or its markers.

The [repeated-reset extension](../results/aki_repeated_reset_eye_v1/COMPLETION.json)
weakens the reset premise further: the 25 initial cells may contain repeated
characters, so only equal register identities are required to agree at their
source positions. Each body may still choose its own reset contents and phase;
there is no common-reset or reverse-injection requirement. The exact screen
tested English and Finnish snapshots with letters-only and collapsed-space
normalization, all eight bodies and all three phases. It completed **96 scans
and 57,521,904 eligible offsets with zero windows and no caps**. The
[independent comparison](../results/aki_repeated_reset_independent_v1/COMPARISON_v2.json)
matches all 96 tapes, counts and maps, along with input/source byte identities
and normalized-source hashes. This excludes only those four source/normalization variants and the
named 25-cell permutations with canonical forward triples under the stated
normalizations. It does not exclude a language, another register size, other
transducers, or the Eye mechanism generally.

The independent bitset matcher later passed 307 synthetic differential checks
against a direct forward-map oracle, including final-offset and cap cases.
These checks followed the actual audit. An independent control start record
was overwritten when its actual-audit marker was saved; the original control
marker bytes are unavailable. The [bookkeeping disclosure](../results/aki_repeated_reset_independent_v1/BOOKKEEPING_ADDENDUM.json)
and a labeled transcript preserve that limitation. Synthetic results remain
intact, and actual case markers preceded their input reads.

The [native unknown-reset calibration](../results/aki_native_language_controls_v1/COMPLETION.json)
tested recovery without exposing the planted key or heldout tapes to the solver,
on two constructed 914-event plants. The fixed English
alphabet was `ABCDEFGHIKLMNOPQRSTUVWXYZ` and the fixed Finnish alphabet was
`ABCDEFGHIJKLMNOPQRSTUVÅÄÖ`; these are controlled 25-symbol subsets, not full
language alphabets. The plants were generated from public-text windows using
the full 0..124 trigram domain, whereas the actual first-eight trial used the
observed 0..82 domain. Across eight tapes, the EN plant exposed 23 distinct
reset labels and the FI plant 18; the actual first-eight tapes use all 25
labels, so those plants had lower label coverage than the actual trial.
The native solver received only the first six tapes plus the source-prefix
model, then recovered all observed mappings and decoded both withheld bodies
exactly in each language (228/228 characters, 2/2 bodies). The English run's
two unobserved reset entries happened to match the planted full key; this is
coincidence, not identification. Seven Finnish reset entries were unobserved,
so its full key remains underdetermined. The
[independent saved-artifact audit](../results/aki_native_language_review_v1/result.json)
replayed all saved trigrams and tapes without reopening text or inputs, checked
the disjoint training/target boundaries and fit-only solver interface, and
confirmed the metrics. It did not rebuild the dense language model or its score.
This is a synthetic/public-text capability control, not evidence that Aki's
automaton generated the Eye values. An earlier Python solver failed its
synthetic blind-recovery control, and both public-text attempts reached the
fixed process cap. The native calibration followed those failures, so this
method was not an untouched, preregistered selection.

The [restricted-domain encoder control](../results/aki_restricted_encoder_root_review_v1/result.json)
separately establishes known-key feasibility under the 0..82 observation
domain. A balanced 914-event synthetic text uses one shared 25-symbol key and
the same identity reset at each body; the frozen encoder selected values only from
0..65, replayed all eight bodies literally, and used all 25 output labels in
each body. This does not exercise all 83 values, recover an unknown key, or
test natural text. The earlier first-symbol failure is preserved separately.

The [trigram action quotient](../results/aki_trigram_quotient_independent_v1/result.json)
was independently replayed from the source permutations. All 125 triples
produce 86 distinct full permutations and can reach all 25 reset identities at
both taps. Restricting the menu to values 0..82 gives 68 permutations and
reaches 24 identities at cell 3 and 23 at cell 19. These finite counts do not
explain why an 83-value alphabet would be used, and do not establish a key.

The subsequent [six-case native trial](../results/aki_native_eye_trial_v2/COMPLETION.json)
tested English and Finnish with three fixed body-global tap phases. It is an
exploratory heuristic search using the first six of the extensively reused
first-eight messages; its fit/withheld division was 677/237 characters, not a
blind split. The six cases completed, but
none yielded a coherent message among the 48 decoded full texts, and no key or
plaintext was verified. The
[saved-output audit](../results/aki_native_eye_saved_review_v1/attempt_02/review.json)
confirmed that the 48 saved tapes match the named phase results and that their
keys reproduce the saved decoded text. It did not reread the input or corpus,
re-encrypt the original values, or independently rebuild the language model.
This inconclusive search does not exclude the transducer, a language, or other
reset/phase rules.

The [local historical/script review](../results/historical_script_next_model_v1/review.json)
found no new specified mechanism in the inspected notes. Its
[scope addendum](../results/historical_script_next_model_v1/SCOPE_ADDENDUM.json)
clarifies that historical attribution is not required to test a finite
empirical mechanism, such as the one-null model.

The [hidden-wheel graph screens](HIDDEN_WHEEL_GRAPH_BOUNDS.md) now provide
actual, independently checked constraints without aligned-plaintext premises.
A 78-endpoint two-hop certificate requires a containing cyclic step interval
of width at least 40, at every offset and common nonzero scale. The fixed
Q={0,33,...,58} subcase also has 37 six-edge contradictions. These overlap;
they are not independent statistical discoveries. They leave arbitrary
nonconsecutive steps and other update rules open. A full-size key-recovery
control is the next gate before trying an unknown-step actual key search.
The [modulo101 source review](../results/mod101_next_test_design_v1/review.json)
identified no new specified generator to test. Its
[scope correction](../results/mod101_next_test_design_v1/SCOPE_ADDENDUM.json)
allows explicit mathematical or empirical tests without authenticated provenance.

The bounded [current primary-source review](../results/current_primary_leads_v1/findings.json)
inspected two project status reports and a recent wheel-reading proposal. It
found no complete decoder in those sources; this is not a global absence claim.
The wheel-reading idea needs a full rule and key specification before it can
be compared with the already tested static-coordinate models.

The earlier design work stays separate from actual Eye evidence: a
[fixed-step hidden-wheel proof and synthetic controls](../results/hidden_wheel_design_v1/DESIGN.md)
have an [independent source review](../results/hidden_wheel_design_review_v1/review.json),
while an [unknown-step edge-coloring proposal](../results/hidden_wheel_graph_design_v1/DESIGN.md)
reduces to the existing degree bound. A
[variable-width overlap theorem](../results/structural_stationary_design_v1/DESIGN.md)
gives exact capacity K+2 for distinct length-1-to-3 words under a connected,
shared one-character overlap rule. An
[independent proof review](../results/variable_overlap_proof_review_v1/review.json)
confirms that reusing the earlier verified first-eight connectivity certificate
implies K>=81 for this narrow model. This is derivative evidence, not a new
independent observation; it does not constrain ordinary concatenation.
That design-only checkpoint had no actual-input run. The subsequent hidden-wheel
screens are recorded above; none recovers content.

The [rank-deletion inventory bound](RANK_DELETION_SUPPORT.md) now excludes
shared books of at most 41 ranks for every static alphabet order. A separate
per-body argument still requires 34 ranks even with independent static keys.
The [Bacon orientation test](BACON_ORIENTATION_SCREEN.md) supplies a distinct
historically grounded screen: no common classification/framing passes all
eight bodies; one classification survives independent per-body framing but
has supplied no verified plaintext. Both results are independently checked.
The [all-label hold resource inequality](HOLD_RESOURCE_DOMINANCE.md) illustrates
another decision-tree gate: its synthetic improvement cannot apply here,
because the known event count caps it below the bound already established.
No new Eye run was made for that formula.

The [prefix-grammar boundary diagnostic](PREFIX_GRAMMAR_BOUNDARY_DIAGNOSTIC.md)
now explains why the four complete parses survive: their completion depends
only on the first 1 to 7 original body trigrams. An independent implementation
replayed 3,998 conditional controls and all minimal boundary certificates.
Preserving the first seven trigrams reproduces the full-leaf selection
criterion in 1,992 of 1,999 controls. This is an explicitly adaptive explanation,
not a new blind test or a general exclusion. The branch is off the shortlist
until it supplies a prediction about the interiors or a concrete semantic rule.

Review the open routes before allocating another batch of work. A repeated
search needs a new structural prediction or demonstrated capability gain;
changing language or increasing a cap alone is not progress. The map is a
curated index, not an exhaustive catalogue or a probability ranking. Its
browser pins are personal navigation; only ledger edits change research status.
After updating the ledger, rebuild with `python scripts/build_research_map.py`,
then check it with `python scripts/build_research_map.py --check` and
`node tests/test_research_map.cjs`. Publish linked evidence before rebuilding.

The audited on-demand variable-unit matcher recovered the unchanged whole-book
Finnish plant with 49 used labels at 163,491 nodes; English remained UNKNOWN at
200,000 nodes. The subsequent [four-case Eye source screen](../results/variable_unit_eye_source_screen_v1/COMPLETION.json)
also reached 200,000 nodes in every English/Finnish and forward/reverse case,
without a key or plaintext. These outcomes are inconclusive, not exclusions.
Calibration and actual Eye evidence now have separate child nodes in the map.

Separate [structural](../results/decision_tree_branch_review_v1/review.json) and
[historical](../results/decision_tree_historical_review_v1/review.json) reviews
found no new experiment to prioritize within their bounded scope. A primary
source is useful but is not required for a mathematical invariant or a simple
empirical model with a frozen menu and controls; the structural review's
[addendum](../results/decision_tree_branch_review_v1/addendum.json) makes this
distinction explicit. None of these reviews closes a broader branch.

A subsequent mathematical pass produced a [whole-family overlap bound](OVERLAP_FAMILY_BOUND.md)
with an independently verified first-eight graph certificate. This generalizes
the earlier fixed-width tests; it does not identify the cipher. The subsequent
[synchronous card-pair screen](PREFIX_PAIR_WINDOWS.md) completed all 47 local
ASCII-rank windows, with no additional rank pruning over the one-card fixed
point. An independent implementation reproduced all 47. The unrestricted-rank
screen remains inconclusive: 13 feasible windows, 28 transition-capped and 6
unprocessed at the process cap. This local filter is off the next-test shortlist;
repeating it requires a new constraint or demonstrated capability gain.

The full all-label cycle-assignment solver's positive guard was repaired and
reviewed; that exact solver's controls remain abstract and small.
Both the original [design review](../results/structural_designs_review_v1/review.json)
and the [corrected-control review](../results/hold_controls_v2_independent_review/review.json)
remain available. A separate [eight-designated-label relaxation](HOLD_ASSIGNMENT_PAIR_BOUND.md)
has now passed independent exhaustive tiny checks and an 83-card physical
control. Its first-eight screen covers all 83 holds with no UNKNOWN cases:
82 valid bounds and one forbidden hold. An independent implementation certifies
at least 20 code positions for every valid hold, excluding support sizes at
most 19 within the fixed-hold, common-reset, arbitrary-base model. The producer's
same-input comparison is 17 to 20; the historical all-nine bound of 18 used a
different input. The relaxation still permits reuse of nondesignated labels
between cycles. It supplies no feasible key; 27-position models remain open.
The decoder-side shared-map proposal is deferred; its partial coloring
demonstration is not a general rotor-cipher result.

**No plaintext, language or complete decoder has been identified.** An earlier
follow-up tested a corrected cumulative cube-state model: 15 command-assignment
classes, two physical reading directions, and English, Finnish and Latin.
All nine constructed state-map controls recovered fitted keys and withheld
text exactly. The 90-setting actual search produced no coherent complete
candidate in review of its 720 decoded bodies. This is a finite heuristic
failure, not a language or cipher-family exclusion. Separately, an independently
verified lag-83 bound excludes the stated period-83 additive-key model over
F83 with a consecutive alphabet of at most 30 ranks. Full assumptions, outputs
and checks are in the [Luna checkpoint](LUNA_BREADTH_CHECKPOINT.md).

The earlier prefix-language and corrected Latin stationary-homophone
follow-ups also produced no verified plaintext. Their successful constructed
controls, actual outputs and scoped limitations remain preserved. Synthetic
recovery demonstrates capability under its assumptions; it does not identify
the Eye generator.

The earlier neighbor-Hall difference-model attempt ended UNKNOWN_LIMIT. Its independent
post-check and ROOT acceptance preserve that inconclusive classification; it
neither rejects the model nor supplies a candidate. More bookkeeping or a
larger repeat of that search is not the next discovery step.

## Breadth revision after the language experiments

The user requested broader parallel work on 2026-10-04. The 100-worker campaign
is complete, with its scoped findings and corrections preserved in the
[campaign ledger](../results/luna_breadth_campaign_v1.json). Its focused language
follow-ups are also complete. Further stationary-homophone language variants
are deferred pending a new mechanism-specific prediction. The earlier breadth
revision gave three different mechanisms small, discriminating tests:
coordinate fractionation before character decoding,
fixed directed-edge paths as non-text data, and fixed variable-length
codewords. These are separate hypotheses, not cumulative assumptions in one
model. Each test states its premises and retains negative or inconclusive
outcomes; synthetic recovery alone is not Eye evidence. The Latin source
metadata subsequently supported the separate calibration described above.

The [first breadth batch](BREADTH_SCREEN.md) is now complete: the coordinate
screen and loop-free-edge test give exact, narrow exclusions, while the
variable-length prototype passes its tiny controls and remains untested on
actual messages. The full results and assumptions are retained together.

## What the earlier tests actually leave open

The [stationary homophone study](HOMOPHONES.md) assumes that selected,
nonidentical ciphertext passages contain identical plaintext. Its contradiction
depends on that assumption. It explicitly leaves ordinary stationary
homophones open without those guessed correspondences.

The [lore crib](LORE_CRIBS.md), [full lore](LORE_ALL_TEXT.md),
[Lumikki](LUMIKKI_ALIGNMENT.md), and [Finnish anthology](WHOLE_FINNISH_SOURCE.md)
screens test specified source editions, framing and cipher properties. They
do not exclude Finnish, historical prose, alchemy texts, or source-text use in
general. A historical source can also be written in a modern language; script,
language and cryptographic transformation are separate questions.

Nearly uniform frequencies over 83 ciphertext symbols do not by themselves
exclude a many-to-one symbol-to-letter map. Combining several symbols into one
plaintext letter changes the frequencies. Likewise, absence of equal adjacent
cipher symbols does not establish a unique state machine. Candidate families
must explain these observations, but the observations do not choose the family.

## Priority experiments

| Direction | Falsifiable prediction | Main limitation |
| --- | --- | --- |
| Stationary homophones plus historical quotations | Every repeated cipher symbol denotes the same character throughout a complete source passage. | Tests named texts and normalizations; does not identify a language from a failed match. |
| Historical alchemical texts in English and Latin | A fixed encoding and shared key explain complete passages and additional messages. | Alchemy in the game is motivation, not evidence that a particular book supplies Eye plaintext. |
| Finnish epic and older orthography | Exact edition-specific passages survive the cipher constraints with declared treatment of accents, spacing and punctuation. | Different editions and translations must not be silently mixed. |
| Bounded ciphertext feedback | Equal preceding contexts and current cipher symbols imply equal plaintext under the fixed-memory decoder. | Does not cover arbitrary hidden state or prove the context length. |
| Syllabic or polygraphic codebook | Each symbol consistently expands to one fixed letter-group under one bounded dictionary. | Extra dictionary freedom can overfit; segmentation and validation must be fixed. |
| Historical runic writing | A specified alphabet and transliteration rule account for whole messages consistently. | Shape resemblance and isolated word matches are insufficient. |

The historical decipherment of [Copiale](https://aclanthology.org/W11-1202.pdf)
provides a useful method: compare symbols by their surrounding contexts and
test homophonic interpretations against language patterns. It does not supply
an Eye key, and thematic similarity is not evidence of a connection. Research
on [undersegmented ancient scripts](https://aclanthology.org/2021.tacl-1.5/)
uses explicit phonetic and related-language assumptions; it is not a general
translator for arbitrary unknown symbols.

Historical corpora under consideration include the Finnish
[Kalevala, Gutenberg 7000](https://www.gutenberg.org/ebooks/7000), Crawford's
[English translation, Gutenberg 5186](https://www.gutenberg.org/ebooks/5186),
and Newton's English/Latin [Tabula Smaragdina manuscript](https://newtonproject.ox.ac.uk/catalogue/record/ALCH00017).
The two downloaded Kalevala snapshots are recorded in
`data/reference_texts/kalevala_manifest.json`. The current electronic editions
are not asserted to match files available to the puzzle's author.

## First experiment: exact stationary-homophone source windows

This experiment is distinct from the earlier common-reset and guessed-phrase
tests. For ciphertext body C and a source window P of equal length, require

`C[i] == C[j]  =>  P[i] == P[j]`.

The completed [Kalevala screen](HOMOPHONIC_KALEVALA_SCREEN.md) found zero full
matches in 128 cases and 76,695,872 window comparisons. The completed
[Newton screen](HOMOPHONIC_NEWTON_SCREEN.md) likewise found zero matches in
192 cases and 262,768 window comparisons, keeping the English Tablet, Latin
Tablet and Latin commentary separate. Neither result excludes a language.
A [language-informed key search](HOMOPHONIC_LANGUAGE_SEARCH.md) has passed
known-text calibration for English and Finnish. It searches for a stationary
homophone key without requiring the plaintext to quote a selected source.
Its synthetic recovery results do not identify an Eye plaintext or language.
The subsequent fixed first-eight screen produced no verified plaintext in
either language or reading direction. The complete outputs and paired
shuffled controls are preserved; this finite heuristic failure is inconclusive.
A [COPY-operator extension](COPY_OPERATOR_SOURCE_SCREEN.md) completed an exact
screen of the same five text sections: no matches under the optional-repeat
rule. The [unknown-text COPY search](HOMOPHONIC_COPY_LANGUAGE_SEARCH.md) has
since passed four known-answer controls, recovering both planted operators
and 99.18%/100% of withheld English/Finnish COPY characters. The subsequent
fixed Eye run produced no verified plaintext. Three selected operators were
absent from fitting, so their role had no fitting evidence. The fourth did
appear but supplied no coherent complete decoding. Full results and matched
controls are preserved; this finite failure does not exclude the mechanism.
A [full-coverage calibration](HOMOPHONIC_HIGH_COVERAGE_CALIBRATION.md) then
tested all 83 labels during fitting. All twelve positives passed with the
unchanged search, and eleven recovered the withheld text exactly. This rules
out symbol count alone as a failure on these constructed examples, without
claiming they reproduce the unknown Eye encoder. The subsequent
[letters-only study](HOMOPHONIC_LETTERS_LANGUAGE_SEARCH.md) rebuilt the language
statistics with spaces removed before splitting. All twelve constructed
controls passed and nine recovered withheld text exactly. Its fixed Eye run
produced no verified plaintext; independent audits confirmed both computations.
One shuffled candidate's withheld decoding is invalid because COPY starts a
body, and no replacement winner was selected. The subsequent Latin study
added an ordinary unknown-text homophone search beyond the earlier exact
Newton quotation screens, but likewise recovered no verified plaintext.

Different cipher symbols may denote the same character. This is exactly the
condition for a function from observed cipher symbols to candidate characters
to exist. A representative position for each repeated symbol suffices to check
all of its required equalities. This statement is independent of language,
numeric ranks, alphabet size and inter-message reset assumptions.

The first screen permits a different function per body. That relaxation avoids
rejecting a candidate merely because messages might use different keys. It
does not establish the common key needed by a particular proposed solution.

Before reading Eye input, the choices are fixed as follows:

- Two named corpora: the downloaded Finnish and English Kalevala snapshots.
- Eight complete bodies, after the initial marker; the ninth remains withheld.
- Both forward and reversed ciphertext order, each against forward source text.
- Four normalizations: uppercase letters with accents preserved or combining
  marks removed, each with spaces retained or removed. Retained whitespace is
  collapsed; punctuation is deleted. No character is invented or rewritten to
  improve a match.
- The text between the Gutenberg START and END marker lines is searched,
  including any headings or introductory material inside that envelope.
- Every eligible contiguous offset is tested, including the final one. All
  passing windows are counted; at most three examples per case are displayed.
- The actual run writes an exclusive start record before opening RAW. Only the
  physical header and first eight records are decoded. Whole-envelope hashing
  may include opaque ninth bytes, but no ninth text or integer is decoded.
- Synthetic checks precede the actual run and compare the optimized predicate
  with an independent direct mapping construction, including many-to-one
  mappings, contradictory repetitions and boundary cases.

Zero matches is an exact rejection only of the named source/normalization/
whole-window/stationary-character combination. No probability or language
exclusion follows. Any surviving passage remains a lead: it needs controls for
accidental fits and independent validation on data not used to choose the
mapping. A common-key claim additionally needs one mapping across bodies;
separate keys require a specified key policy. A proposed encoder must explain
the observed cipher choices. For randomized homophones this means a specified
legal selection rule, not identical output from every random run. An arbitrary
many-to-one decoding alone does not specify an encoder.

Progress will be reported as a concrete candidate, an exact scoped rejection,
or an inconclusive test. A readable fragment or improved score is not a solution.
