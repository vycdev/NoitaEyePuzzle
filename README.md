# Noita Eye Messages investigation

Reproducible research into the nine Eye Messages. **No solution is claimed.**

Open [the research decision tree](research-map.html) to explore hypotheses by
the properties they require. Each node records its rule, finding, exact scope,
evidence and next discriminating test. The page works offline and supports
search, status filters, collapsible branches and local pins. It opens in a
step-by-step view: choose a property to see its immediate child choices and the
rules along the path. Seven starting cards make the alternatives visible before
entering the tree. Each selection offers a direct return to its parent variants
or to all routes, and a short guide explains what a passed, contradicted, capped,
or synthetic test permits us to conclude. Filters separate inconclusive searches
and synthetic calibration from scoped exclusions.
Switch to **Full tree** to compare all branches; search
always covers the entire ledger. Select a method to
see the rules along its whole branch, then follow narrower tests or related
routes. The opening **Review stopped tests** shortcut surfaces excluded,
inconclusive and deferred branches with their revisit conditions. Route cards
show entry conditions, and child cards identify method or gate choices. Immediate child choices are grouped by node kind, and the selected node shows a descendant count and status summary. A coverage overview compares recorded work across all seven routes.
The maintained
ledger is [data/research-map.json](data/research-map.json); after updating it,
run `python scripts/build_research_map.py` and `node tests/test_research_map.cjs`.

The map covers seven research routes. Child choices display their
required rules, each status explains how to proceed, and a saved-progress panel
shows the latest checkpoint. Filters explicitly flag a hidden selection.
Every branch states when to follow it. These entry conditions describe
which hypothesis to test; moving down a branch does not mean its rules passed.
Excluded, capped and deferred tests also state **what must change before
revisiting them**, with links to stronger tests where available.

## Latest checkpoint (2026-10-08)

Independent union and prefix certificates now exclude the exact unknown-order,
first-eight global coordinate model for every width B=1..300, with forward
phase zero, omitted markers, six digit-slot axes per body, a shared injective
codebook of at most 30, and only the final incomplete global block ignored.
The [union review](results/union_context_checkpoint_v1/UNION_EYE_REVIEW_RESULT.json)
excludes B=130 and B=135..139; its other 16 singleton paths replay to full
global support 121..125, not cap-30 candidates. The
[prefix review](results/union_context_checkpoint_v1/PREFIX_REVIEW_RESULT.json)
certifies all order/axis assignments for B=131..134 and B=140..300. This
closes only that finite first-eight model; B=301 onward, other framing choices
and all-nine ordering remain open. No ninth raw message was read; public facts
derived from all nine are already known.

A separate contextual method recovers four of four **generated controls**,
but fits all eight bodies and provides no held-out result ([run summary](results/contextual_fresh_recovery_v1/RUN_SUMMARY.json),
[independent review](results/contextual_fresh_review_v1/REVIEW_RESULT_v13.json)).
Its exploratory actual Eye search found no legal finalist in English or Finnish
among 24 unique maps per language and remains UNKNOWN. Independent review
verified all 48 maps illegal, with none satisfying five A-B-A same-class
constraints; this is a candidate-pool failure, not a language or method
exclusion. The 24-class packing result is an upper bound, not a required
alphabet size. Revisit only with a new legal-seed rule, not the same seeds,
budget or scorer ([producer summary](results/contextual_eye_search_v1/RUN_SUMMARY_v2.json),
[independent audit](results/contextual_eye_review_v1/REVIEW_RESULT_v2.json),
[scope correction](results/contextual_eye_review_v1/SCOPE_CORRECTION.json)).
The generated-word model has only synthetic normalization and segmentation
checks; it has not scored candidates or target text. A bounded breadth review
proposed no new discriminating test and closes no family.

A later synthetic coordinate calibration tested a two-ended L/R order traversal
and a corrected domain-packing bound. Tiny exact checks pass, but the L/R suite
caps on all 30 full-size positive/null cases and the v2 endpoint pilot caps on
all four cases; there was no demonstrated large-width gain and no actual run.
The method remains deferred until stronger pruning or recovery is demonstrated,
not until its budget is enlarged ([design outcome](results/coordinate_largeblock_design_v1/COMPLETION.md),
[independent audit](results/coordinate_largeblock_review_v1/AUDIT_RESULTS_REVISION_03.json),
[v2 endpoint pilot](results/coordinate_largeblock_design_v1/domain_bound_v2/pilot_v1/PILOT_RESULTS.json),
[corrected independent bound addendum](results/coordinate_largeblock_review_v1/DOMAIN_BOUND_V2_ADDENDUM_v2.json)).

A synthetic merge-repair review confirms that coarsening cannot add depth-one
recency violations and repairs all 945 tested map/word cases; it demonstrates
no full recovery ([review](results/recency_merge_repair_review_v1/REVIEW_RESULT.json)).
A fresh legal-seed search selected physically legal finalists on four fixed synthetic controls, but exact recovery was 0/4. The selected maps match 82/83 key entries and 910..913/914 characters, with 5/8 or 7/8 exact bodies. Three controls completed hard-legal chains; EN_925 remains search-limited because its shared score cap skipped every hard-legal chain. The independent audit recomputes chronology and channel probability, and checks ranking only conditional on saved finalist text scores; it does not rescore the full contextual text objective ([scope correction](results/recency_legal_seed_trial_review_v1/SCOPE_CORRECTION.json)). All eight bodies were fitted, so this is calibration only: no holdout, actual-data inference or full recovery ([independent audit](results/recency_legal_seed_trial_review_v1/REVIEW_RESULT_v3.json), [producer evaluation](results/recency_legal_seed_design_v1/attempt_06/EVALUATION_RESULT.json), [cap-control review](results/recency_legal_seed_review_v1/attempt_17_CAP_CONTROL_OBSERVATION.md)).

A separate post-hoc scan of overlapping windows in two selected public-source
first-60% prefixes after letters-only normalization records 1,198 of 384,902
English windows and 0 of 270,872 Finnish windows at the five-XXX threshold.
Each of the five known A-B-A events requires an XXX triple in one-character
depth-one pools; count those triples only within each of the eight split bodies,
never across a body boundary. This is descriptive only, not a p-value or language/mechanism
exclusion. The producer reported that its earlier broad recursive search exposed matching
trace fields from a truth-containing file, invalidating its whole-session
zero-truth-access claim. The independent scanner used only its named public
references and read no truth artifact; this does not erase the incident ([census](results/legal_seed_coordinate_checkpoint_v1/RUN_COUNT_REVIEW_RESULT.json),
[incident](results/recency_run_language_diagnostic_v1/INCIDENT.json),
[scope erratum](results/recency_run_language_diagnostic_v1/SCOPE_ERRATUM.md)).

A public cumulative-side-count proposal for the fixed-insertion deck was
compared with the existing equations and is already represented in that route.
The comparison checks 45 synthetic configurations and 3,105 first/repeat rank
equations; it adds no new constraint or actual-data test ([review](results/insertion_count_formulation_review_v1/REVIEW.md),
[primary-source update](results/eye_primary_update_v1/REPORT.json)).

The fixed-order [global cross-body coordinate screen](results/global_block_eye_screen_v1/RESULT.json)
verifies a necessary bound of at least 53 for every global block width B=1..914,
excluding all those widths under the fixed body order, forward direction, phase
zero, one of six digit-slot axes per body, and an injective codebook cap of 30.
The certificate checks 150,744 group-axis assignments, but each group
uses at most three body axes; these are not full shared eight-body axis
witnesses. The first eight messages were reused, markers were omitted, no ninth
body was read, and no plaintext was recovered. Other body orders, phases,
directions, and widths above 914 remain open; widths above 914 have no complete
global block in this prefix. The registered screen used cap 30; its stronger
necessary bound also rules out injective codebooks of sizes 31 through 52 under
the same framing. No codebook of size 53 or more was constructed, and general
noninjective plaintext mappings remain open.

This result uses blocks across body boundaries. A verified tiny example gives
different outputs for per-body truncation (`[1,5]`) and global concatenation
(`[6,0]`), so the earlier leading-short-block per-body bound of 64 does not
exclude this model. Synthetic controls cover 45 width cases and 7,020 joint
axis assignments, plus five full-size positives. The original checker source
was overwritten and could not be recovered exactly; the screen is supported
by the separately pinned [cli audit revision](results/global_block_factor_gate_v1/cli_audit_revision_v2/RUN_SUMMARY.json)
and [independent certificate verification](results/global_block_eye_screen_v1/VERIFICATION.json),
with the recovery caveat documented in [SOURCE_RECOVERY_NOTE](results/global_block_factor_gate_v1/SOURCE_RECOVERY_NOTE.md).
The [unknown-order singleton-triple screen](results/coordinate_singleton_eye_v1/RESULT.json)
minimizes a necessary bound over all 40,320 whole-body orders and six axes per
body. The exact model uses forward global blocks from phase zero, omitted
markers, all 8! orders, one digit-slot axis per body, and a shared injective
codebook cap of 30; only the final incomplete global block is ignored. The earlier [screen](results/coordinate_order_eye_v1/RESULT.json) excludes B=1..114. The [independent replay](results/branch_rules_checkpoint_v1/COORDINATE_REVIEW_RESULT.json)
extends this through B=129: it verifies 89 widths B=115..203, 79,032
factors and 474,192 axis counts; bounds for B=115..129 are 31..47. Thus the two
scoped screens close B=1..129 only under these assumptions. Widths B=130..203
remain UNKNOWN; B>203 have no singleton support in this relaxation. The first
eight messages were reused; no ninth raw body was read and no plaintext or full
shared axis/key witness was found. This does not exclude the coordinate family
or broader coordinate rules.

The [singleton-triple calibration](results/coordinate_singleton_triples_v1/COMPLETION.md)
passes exhaustive tiny order/axis controls and four planted encoders, while
showing a width-dependent null screen. A separate
[singleton-union calibration](results/coordinate_singleton_union_design_v1/COMPLETION.md),
independently reviewed in [UNION_REVIEW_RESULT](results/branch_rules_checkpoint_v1/UNION_REVIEW_RESULT.json),
passes 10 synthetic cases over 12,960 literal order/axis assignments. It rejects
all five frozen nulls at B=136 while retaining the planted positive with union size
26; at B=150 all tested unions have size 3 and are inconclusive. This union is
still a necessary singleton check: multi-body outputs can enlarge the codebook.
Any actual-input test needs its own frozen protocol. No recovery of a key or
plaintext is claimed. The broader coordinate route remains open and the messages
remain unsolved.

Recent fixed-insertion controls still do not establish a key. Unknown-k search
recovered exact repeated-event ranks in 3/6 controls; one 26-symbol control fit
20 rank bins but matched 0/406 planted ranks. With palettes and sides supplied, two of six
controls produced full witnesses, replaying 1,828 emits, with post-first rank
agreement of 906/906 and 898/906. Unknown-palette order search capped in four
cases and found two invalid selected sides, neither a global exclusion. The
corrected anneal included all 906 post-first events and failed to fit all six
controls (supports 66, 67, 70, 66, 79 and 75). A separate [root replay](results/order_and_boundary_checkpoint_v1/PALETTE_VERIFICATION.json)
verified all six anneal objectives and 5,436 literal events, and checked all six
mandatory-rank sets; four searches remain capped and two selected sides are
invalid for their inventories. [The erratum](results/insertion_unknown_palette_order_v1/ERRATUM_attempt03.json)
explains why the earlier objective that omitted repeated events is superseded.
These are reused-control calibrations, not blind validation. A subsequent
factorized first-order completion calibration produced full witnesses in 2/6
controls with selected sides supplied; two cases capped and two selected sides
were invalid for their inventories. Independent checks replayed 1,828 full
emits and 17 tiny cases (36,020 literal events). This establishes a calibrated
completion component, not side recovery or an Eye key. A separate joint
full-initial-deck and unknown-depth optimizer is deferred: its frozen schedule
fit 0/4 controls and missed both planted positives despite a positive/null
histogram gradient. The independent replay counted 14,624 candidate events and
1,828 planted events; its 250 tiny order configurations generated 7,250
configuration-event comparisons, not unique events. Attempt 01's 7,312-event
benchmark is mismatched, so no head-to-head improvement is claimed. No actual
input follow-up was run. See the [independent joint review](results/breadth_lexical_order_checkpoint_v1/JOINT_REVIEW_RESULT.json).

The latest unknown-depth Eye search tested selected depths at inventories 20,
26 and 30 under the fixed forward, common-reset, marker-omitted model. It reused
the first eight messages. All three outcomes were UNKNOWN; independent replay
checked 1,257 literal repeated events, with no full candidate and no exclusion.
Do not repeat the unchanged schedule: revisit after a stronger search passes
positive and null controls, or a calibrated first-occurrence constraint permits
a complete replayable candidate. This result makes no claim about untouched
inputs or the ninth message.

An October 8 [bounded public-source delta](results/primary_decoder_delta_v1/report.json)
used four targeted queries and five direct source opens. It found another
researcher-authored analysis of the already-open fixed-insertion family, but no
new completed decoder or authenticated Eye-facing rule. The newly surfaced
repository used mutable URLs; this limited review is not a census or a broad
source exclusion. The [scope addendum](results/primary_decoder_delta_v1/SOURCE_SCOPE_ADDENDUM.json)
discloses the public nine-derived statistics reviewed.

The earlier [forward fixed-insertion side search](results/insertion_side_eye_exploration_v1/RESULT.json)
returned UNKNOWN at inventories 20, 26 and 30. Its best supports were 62, 60
and 58, with 138, 88 and 72 coefficient rows uncovered. This heuristic result
excludes no model and recovers no plaintext. It reused the first eight messages;
the ninth was not read. Do not repeat the same capped schedule: the next useful
step needs a stronger calibrated search or a first-occurrence constraint that
can lead to a complete, independently replayable witness.

The [joint side-bound calibration](results/insertion_joint_gate_v1/attempt_02/REPORT.md)
shows a useful small-case gain: exact side enumeration beats exact graph
coloring in 10 of 64 generated tiny cases, where the graph chromatic number is
2 and the joint minimum rank count is 3. On the larger twelve-graph menu, the
proper coloring certificates use at most 13 colors, but every shared-sign joint
search reached its 5,000-node cap and returned UNKNOWN. This has not established
useful full-size discrimination.

The [side-optimizer controls](results/insertion_prospective_side_v1/ERRATUM.json)
recovered exact repeated-event ranks in 4/6 fresh plants, but none had all 83
labels. An endpoint-key follow-up also recovered exact ranks in 4/6; only 2/6
covered all 83 labels, and both passed the rank/side checks. These results
calibrate recovery of repeated-event ranks and sides, not a complete key.

The [canonical LZW consistency calibration](results/dictionary_forward_consistency_v1/RESULT_v3.json)
checked 5,912 generated fixed-index streams. Availability plus unique adjacent
pairs is insufficient: `[0,1,0,3]` decodes, but its last transition repeats an
extension phrase, so greedy re-encoding differs. The earlier decoder-only claim
was corrected in the linked [erratum](results/dictionary_forward_consistency_v1/ERRATUM_DESIGN.md).
Unknown label-to-index mappings and resets remain unresolved; this is not an
Eye-data result.

The earlier [fixed-insertion graph calibration](results/fixed_insertion_rank_graph_v3/REPORT.json)
uses six generated plants with rank inventories 20, 20, 26, 26, 30 and 30,
plus six iid null controls, all across eight bodies and 914 events per case.
Greedy-clique lower bounds were 8–10 on plants and 11–13 on nulls, but every
null bound is at most 20, so none rejects a null at any intended inventory.
The sample ranges separate, but these are lower bounds, not maximum cliques or
exact inventories. This is calibration only: defer any Eye-data screen until
stronger joint constraints or complete-coloring bounds reject null controls at
inventories 20, 26 and 30. The v1 and v2 corrections remain linked from the
ledger because their earlier menus or provenance were invalid.
A [separate verifier](results/fixed_insertion_rank_graph_review_v1/attempt_06/RESULT.json)
checked all 4,892 eligible rank rows, 53,624 claimed edges and 12 reported cliques,
and replayed all 5,484 planted events.

The [single-CLEAR LZW screen](results/lzw_clear_root_v1/RESULT.json)
rejects all 83 possible fixed visible CLEAR labels under the declared greedy,
always-growing dictionary model, in both directions and with zero or one hidden
initial data code (332 settings total). Four repeated-pair windows have an empty
intersection in each direction, so no candidate label can break every
repeated-pair constraint. [Independent certificate replay](results/decision_tree_clear_checkpoint_v1/VERIFY_RESULT.json)
passes all 332 settings and checks four-window minimality in both directions.
The peer reproduction was not blinded: early access to a root-result prefix is
disclosed, and the failed peer source bytes are unavailable; [the retention
erratum](results/lzw_clear_peer_v1/RETENTION_ERRATUM.json) corrects earlier
wording. The test reuses the first eight bodies; no ninth body was read, and no
Eye plaintext was recovered. This closes only the stated single-CLEAR variant;
the hidden-reset branch remains open for other rules.

The latest [fixed-insertion checkpoint](results/fixed_insertion_checkpoint_v1/RESULT.json)
rejects all 18,318 possible first-trio excerpt triples from the pinned whole
Finnish Gutenberg45046 archive under four normalizations and the common-reset,
injective-rank insertion model. Independent source enumeration agrees, and
10,175 independently constructed modular certificates cover every candidate;
each certificate was separately multiplied against the original equations.
This closes that precise source/model combination, not Finnish or the broader
mechanism. No Eye plaintext has been recovered.

The known-plaintext solver also recovers all 28 constructed controls, including
endpoint insertion depths, and agrees with exhaustive tiny oracles on 17,149
cases. A tuple/list replay bug in the first rejection version was caught and
fixed before the actual screen. Failed attempts and the corrected source
protocol are preserved. The decision tree records these controls separately
from the new finite exclusion.

The preceding [dictionary extensions and insertion-deck checkpoint](results/dictionary_extensions_checkpoint_v1/RESULT.json)
adds a distinct fixed-depth insertion mechanism. Its repeated-output ranks reduce
to 82 routed side bits, with 92,732 literal rank checks and an independent affine
proof. The [known-plaintext prototype](results/dictionary_extensions_checkpoint_v1/RECOVERY_REVIEW_RESULT.json)
returns complete witnesses for 8 of 8 fixed generated targets; every returned
witness is independently decoded in full. Known plaintext is supplied. This is
not an Eye decoding, and no new Eye input was accessed.

Separately, previously saved LZW pair certificates require frozen-table initial
inventories of at least 60/59 forward or 79/78 reversed under the stated framing.
Hidden resets must satisfy exact interval constraints. At least five internal
resets are necessary across the eight bodies; a fixed period cannot exceed 47
with a common phase or 68 with separate phases. Passing these conditions is not
a complete compression model. **The Eye messages remain unsolved.**

The preceding [dictionary and anchored-search checkpoint](results/dictionary_anchor_checkpoint_v1/REVIEW_RESULT.json)
adds a distinct growing-dictionary branch. Independent checks find seven repeated
adjacent code pairs across four bodies. These contradict greedy LZW when every
nonterminal phrase adds an entry and there is no internal reset, freeze, deletion
or code reuse. The page keeps other dictionary variants open and links the exact
pair positions and proof. A separate shared-index/reset model requires initial
inventories of at least 43/42 entries forward or 57/56 reversed, depending on
whether one preceding code is allowed. Earlier peer implementation failures are
preserved; the corrected checker agrees on every prefix-depth result.

The anchored placement refinement verifies all 24 returned constructed message
witnesses, but full English remains capped at 200,000 nodes. Finnish uses 2,114
fewer nodes (1.29%) with the same exact result. This does not justify another Eye
source search. **The messages remain unsolved.**

The preceding [placement-filter checkpoint](results/fullbody_checkpoint_v1/REVIEW_RESULT.json)
adds an exact necessary check across each complete body. On generated controls,
it rejects 52 wrong partial keys that pass both older checks. All true planted
placements survive. The full-source comparison, however, shows **no material
recovery gain**: both English searches reach 200,000 nodes, while both Finnish
searches recover exactly and the new version uses only 47 fewer nodes.
The capped Eye search remains closed pending a better capability test.

A conditional Finnish vowel-harmony rule is recorded for future candidates
with independently fixed word boundaries and exception policies. A delegated
coordinate screen accessed Eye input against its design-only instructions;
its [incident record](results/coordinate_triplet_design_v1/INCIDENT.json)
overrides the original report’s exclusion wording. That output is preserved
but does not change accepted conclusions.

The preceding [breadth follow-up](results/breadth_followup_checkpoint_v1/REVIEW_RESULT.json)
checks a specific padding rule: append a common direction digit after
transposition to complete the final visible triple. Independent implementations
agree on all 90 endpoint tests. **All 60 forward settings fail**; six reversed
settings pass because the bodies already share their first output. Those
matches supply no new evidence for a key or plaintext. The unavailable reverse
mode with initial markers included remains untested.

A historical rune-coordinate rule now has a documented source. Its proposed
direct 3-by-8 triple packing permits only 24 emissions, incompatible with the
already recorded 83 distinct labels; this does not exclude encrypted runic
content. Separate prefix controls prevent extending a complete-stream parity
rule to an unfinished eight-message prefix.

An exact joint-pattern check also passes independent controls after a cache
validation repair. It can reject a shared-key assignment that passes separate
label checks, but the measured benefit is narrow. It does not yet justify
repeating the capped variable-length source search. The decision tree records
these distinctions and the preserved failed attempts.

The preceding [decision checkpoint](results/breadth_channel_checkpoint_v1/REVIEW_RESULT.json)
adds independent results in three directions. A clocked wheel with arbitrary
body offsets has **zero compatible source windows across 2,191,614 checks**
for two fixed Kalevala editions and two directions of the first body. Both
implementations recover the planted source windows before agreeing on the
actual result. This closes that precise source menu; the broader wheel model
remains open.

A historical paired-coordinate cipher has a cheaper gate: without padding or
cross-body carry, every independently framed body needs an even number of
visible triples. The recorded lengths contradict both uniform choices about
including the initial triple. Padded variants remain open. Separately, adding
encoder likelihood to the language score still favors a wrong English key
over the known true key. That post-answer diagnostic does not change the
failed recovery gate or claim new plaintext.

The page records these as separate branches with explicit assumptions,
evidence and reopening conditions. Its route cards show every recorded
status, including calibration and deferred work; their counts are not a
percentage solved. Shortlisted branches identify whether they are methods or
validation gates. Failed implementation attempts and corrected controls are
preserved with the checkpoint.

The preceding [exploratory checkpoint](results/eye_context_checkpoint_v1/REVIEW_RESULT.json)
compares English and Finnish on the reused first eight bodies and two shuffled
controls. All six fixed searches finish, but **none of the 180 reported
candidate records satisfies the proposed recency rule**. The complete outputs provide
no verified reading. This is a search failure, not a language or cipher
exclusion: a trivial one-pool key is still physically possible. Two shuffled
comparisons do not establish statistical significance. The tree records the
fixed menu, independent checks and what must change before revisiting it.

Generated controls validate coordinated moves for consecutive `A-B-A`
constraints. They do not pass the natural-text recovery gate. A separate
[primary-code review](results/primary_algorithm_branches_v1/report.json)
classifies the inspected bytewise ARX implementation as a stationary
substitution already represented in the tree, with no Eye-specific key.

The preceding [four-control trial](results/context_search_trial_v1/EVALUATION_RESULT.json)
tests soft-constraint annealing and a character model with five preceding
characters of context. The combined method recovers **909, 914, 902 and 914 of
914 characters**, including **two exact keys**, while the baseline recovers
none exactly. Every combined selection is physically legal, but the full
recovery gate still fails. A wrong English key scores above the true key;
the Finnish failure leaves a better-scoring true key undiscovered. A separate
post-answer census verifies its one-label local trap and a coordinated escape;
that escape also exposes a wrong legal Finnish key above the true-key score. The
selection rules, separate failed serializer attempt, independent checks and
scope are preserved. These are constructed controls; the separate exploratory
Eye run above leaves this exact-recovery gate failed.

A bounded [recency-channel toy replay](results/recency_language_selection_review_v1/REPORT.json)
shows how supplied training evidence can break a constructed tie. The assumed
conditional key prior alone gives 4:1 odds and reverses when the training
unigram is reversed. This is a sensitivity demonstration, not improved recovery
of unknown or held-out text; the existing channel-likelihood caveat and recovery
gate remain in place.

A separate [lexical-selection diagnostic](results/lexical_selection_review_v1/RESULT_v3.json)
uses half empirical word probabilities trained on the first 60% of each book
and half character unigrams, with exact unspaced segmentation. In a fixed menu
of 40 records that includes the truth, the truth beats the best legal wrong
candidate by 17.18 and 12.54 nats for English cases 1 and 2, and 4.27 and
11.97 nats for Finnish cases 3 and 4. This addresses known ranking errors only;
it does not demonstrate unknown-text recovery or a key.

A fresh [lexical-refinement recovery trial](results/lexical_recovery_trial_v1/attempt02/EVALUATION_RESULT.json)
then tested four generated English/Finnish controls at source fractions 0.65
and 0.85, with training fixed to each source's first 60%. Selections were
frozen before truth access. The lexical method recovered three controls exactly,
versus 0/4 for both cipher-only baseline and soft-legal selections; all four
selected maps were legal. FI_065 reached 908/914 characters, 82/83 key entries
and 7/8 bodies, so the full four-case gate failed. All eight bodies were fitted,
not held out. The [independent review](results/breadth_lexical_order_checkpoint_v1/FRESH_REVIEW_RESULT.json)
verified all finalists, pins and native scores. A post-answer audit found the
truth 10.660313 nats below the FI_065 selected score, and all 146 legal one-label
moves failed to improve that score, so the earlier post-answer 40-record
ranking improvement did not transfer perfectly. The [mechanism review](results/lexical_failure_mechanism_v1/INTERPRETATION.json)
finds that H benefits from a higher unigram probability and that one wrong
body spells the in-vocabulary word `HEITTELEVÄT`, while the true
`PEITTELEVÄT` is out of vocabulary. This diagnoses the frozen score; it is
not a new recovery result.

A frozen [contextual lexical diagnostic](results/contextual_lexical_trial_v1/DIAGNOSTIC_RESULT.json)
then rescored only the four already-selected maps and their known truths.
The FI_065 truth leads by **8.880 nats** in aggregate, but loses by **13.265
nats** in body 5; the other three pairs tie. The disputed wrong Finnish word
`HEITTELEVÄT` has 17.067 nats more isolated raw mass than the OOV truth form.
An [independent review](results/contextual_lexical_review_v1/REVIEW_RESULT.json)
confirms the actual 0.5 word / 0.5 contextual-character mixture is valid; only
a metadata field was wrong, reporting removed fallback mass as 0.25 instead of
0.5, as documented in the [metadata erratum](results/contextual_lexical_review_v1/ERRATUM.md).
The [design erratum](results/contextual_lexical_design_v1/ERRATUM.md)
corrects the normalizer concern: because the contextual character distribution sums to
one at every context, token-length mass is context-independent and the old
renewal normalizer remains exact. The diagnostic omits it only because each
comparison is between same-length maps. These are post-answer score diagnostics;
they do not change the **3/4** exact-recovery gate or establish recovery on new
text or the Eye. Other language, cipher and key-generation branches remain open.
The v1 serializer failure and v2 working binary remain preserved; no actual Eye
language search was run.

A separate [finite witness](results/context_search_checkpoint_v1/ROTOR_REVIEW_RESULT.json)
proves that a proposed body-offset rotor screen based only on pair differences
cannot discriminate at a codebook size of 30: an 11-point set already permits
every residue difference. A useful replacement must retain the shared
coordinate and offset constraints.

The earlier [recovery trial](results/recency_language_trial_v1/EVALUATION_RESULT.json)
finds that legal pool splits alone do not produce a working text decoder.
Six fixed constrained searches pass independent physics and score checks, but
their selected English/Finnish outputs recover only **131/914 and 191/914**
constructed characters. An established solver with a larger fixed budget
recovers **912/914 and 913/914**, with one wrong key entry in each. Both wrong
maps are physically legal and score above the true keys. This exposes a text
objective problem as well as a search problem; exact recovery is not achieved.
The tree records the failed gate and the changes required before repeating it.
That calibration checkpoint did not use new Eye input or recover Eye plaintext.

The preceding [independent review](results/clocked_split_checkpoint_v1/REVIEW_RESULT.json)
requires at least **37 code symbols** for a shared 83-position output wheel
that advances once per symbol and resets to the same phase in every body.
Independent implementations agree on all selected occurrence sets and the
exact minima over 538,002 settings. This closes only that model with 36 or
fewer code symbols; it does not exclude every rotor or identify a language.

A corrected constraint solver also discovers legal coordinated pool splits,
escaping the previous single-label move trap on constructed examples. Fixed
English and Finnish fixtures now replay every character and use all 83 labels.
The new full-text trial above now tests that constrained solver and fails its
exact-recovery gate. The tree links the accepted runs,
preserved corrections, sanitized solver input and next recovery gate.

The preceding [independent review](results/partition_rotor_checkpoint_v1/REVIEW_RESULT.json)
strengthens the depth-one recency constraint to at most **24 observed plaintext
classes**. Both implementations agree on every one of 95,367 candidate pools
of sizes one through three. Requiring a legal complement leaves 61 candidates;
a disjoint packing and exact upper certificate agree. This bounds characters
actually used in these messages, not a language's entire alphabet; it supplies
no plaintext or key. The earlier producer's invalid maximum-size summary is
withdrawn; the independently checked candidate census supports the new bound.

The decoder controls also expose a search trap: a valid one-pool key can have
no legal single-label moves toward a valid multi-pool key. Discoverable batch
splits now escape that synthetic trap; complete text recovery remains a gate. A separate
rotor control shows why a decoder-side coloring condition cannot be transferred
to the standard rotating-output model. Both remain solver gates in the tree.

A separate [known-key calibration](results/observable_reset_replay_v1/COMPLETION.json)
now saves and exactly replays both fixed English and Finnish targets. Their
22 and 19 used identities show why unused key entries cannot be a recovery
requirement. This is constructed-text feasibility, not Eye key recovery.

The preceding [independent review](results/recency_framing_checkpoint_v1/REVIEW_RESULT.json)
completes two of those branches on the reused first eight bodies. Five short
returns reject uniform avoidance of the last two or more symbols within each
homophone pool. Even arbitrary memory-changing opcodes need at least five
globally designated labels in that model. Avoiding only the last symbol remains
open, with five forced plaintext equalities. A separate 639,132-setting framing
screen allows a short first coordinate block; both implementations agree that
any shared injective codebook needs at least **64 triples**. These are scoped
constraints, not a key, plaintext, or an all-nine solution.

A new [cyclic-homophone test](notes/HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound)
requires at least **78 plaintext classes** if each class's symbols take turns
in a fixed cycle. This closes only the variant with 77 or fewer classes,
even allowing different cycle orders and phases per body. It uses no guessed
plaintext equalities: 78 mutually incompatible labels provide 3,003 explicit
pair witnesses across the reused first eight bodies. General homophones,
other selection rules, and larger inventories remain open. No plaintext or
all-nine decoder follows. The decision tree records the assumptions, controls,
certificate and remaining alternatives as separate nodes.

The broader [shuffled-pool test](notes/HOMOPHONES.md#shuffled-without-replacement-pools)
allows a new symbol order after every exhaustion. Independent implementations
require at least **33 pools**, with all 528 selected pair witnesses replayed.
With at most q non-pool opcode labels that leave ordinary pool state unchanged,
the number K of ordinary pools must satisfy **K + q >= 33**.
A separate [body-local framing screen](notes/BREADTH_SCREEN.md#body-local-fractionation-axes)
lets each body choose its digit-slot order, direction and reset period. Both
implementations agree on all 10,968 settings and ordered decoded-vector hashes;
any shared codebook needs at least **67 distinct triples** in that model.
Neither result identifies plaintext or excludes a language.

The latest [fixed-hold screen](notes/HOLD_ASSIGNMENT_PAIR_BOUND.md) independently
requires at least **25 code positions**, excluding supports of 24 or fewer in
the specified common-reset model. All eight bodies begin with card 66, allowing
a support-preserving normalization to one known suffix hold. Grouping all cycles
of each length raises the preceding bound of 24. Both implementations agree on
all 82 time sets, 117,504 individual/group table cells and the grouped partition.
A 27-position model remains open; no key or plaintext follows.

A separate [one-null-symbol calibration](results/homophonic_null_natural_v1/attempt_06/COMPLETION.json)
recovers the complete shared keys and source offsets of two constructed English
and Finnish plants, each with 914 events and all 83 labels. An independent
saved-output audit re-encodes both plants exactly. The subsequent
[one-null source screen](results/homophonic_null_screen_independent_v1/COMPARISON_RESULT_FINAL.json)
independently finds no witness in either selected Kalevala edition under
letters-only normalization and forward/reversed ciphertext order. This excludes
those four finite source variants, not a language or the general one-null
model. The earlier calibration's public-source hash-ordering deviation and
failed preflight attempts are retained.

An independent [25-cell register screen](results/aki_25cell_independent_screen_v1/attempt_03/ROOT_COMPARISON.json)
also finds no compatible source window in the two selected Kalevala editions,
with either letters-only or collapsed-space normalization. Both implementations
complete all 96 body/phase comparisons, covering 57,521,904 eligible offsets.
This excludes only the specified 25-cell permutations with distinct initial
symbols and the named source variants. It leaves unknown plaintext and other
register rules open.

A follow-up [repeated-reset screen](results/aki_repeated_reset_eye_v1/COMPLETION.json)
removes the distinct-reset-symbol premise: repeated register identities must
still agree on a source character, but different identities may now share one.
Across English and Finnish, letters-only and collapsed-space normalization,
eight bodies and all three phases, the screen found zero windows in 57,521,904
offsets with no caps. Its [independent comparison](results/aki_repeated_reset_independent_v1/COMPARISON_v2.json)
matches all 96 tapes, counts and maps and the pinned input/source identities.
This closes only those specified 25-cell permutations and source variants; it
does not exclude other register rules, languages or ciphers.

A [native unknown-reset calibration](results/aki_native_language_controls_v1/COMPLETION.json)
recovered all observed labels and both heldout bodies (228/228 characters)
for constructed English and Finnish plants. It used artificial fixed
25-character alphabets and the full 0..124 trigram domain; their eight tapes
exposed 23 and 18 reset labels respectively, compared with all 25 on the
actual first-eight tapes. Two English reset entries happened to match despite
being unobserved, while seven Finnish entries remain undetermined. Earlier
Python controls failed blind synthetic recovery, and the public-text attempts
reached their fixed time caps; the native calibration followed those attempts.
The [independent audit](results/aki_native_language_review_v1/result.json)
replayed the saved plants and checked the fit/heldout boundary without
rereading the public text. This is a capability control, not an Eye decoding.

A separate [restricted-domain encoder control](results/aki_restricted_encoder_root_review_v1/result.json)
shows that a known 25-symbol key can encode and replay a balanced 914-event
synthetic text using only values 0..65, within the observed 0..82 domain. All
25 output labels appear in each body. This is a known-key feasibility control,
not unknown-key recovery or a natural-text result; it does not cover every
value in 0..82.

The [trigram action count](results/aki_trigram_quotient_independent_v1/result.json)
is 86 distinct permutations over all 125 triples, versus 68 over the prefix
0..82; the latter reaches only 24 origins at cell 3 and 23 at cell 19.

The subsequent [six-case actual trial](results/aki_native_eye_trial_v2/COMPLETION.json)
was heuristic and fit on the first six of the extensively reused first eight
(677/237 fit/withheld characters), so it was not a blind split. All six runs
completed, but none yielded a
coherent message among the 48 decoded full texts; no key or plaintext was verified.
Its [saved-output audit](results/aki_native_eye_saved_review_v1/attempt_02/review.json)
confirmed saved tape/text consistency, without re-encrypting the original
values or rebuilding the language model. The decision tree now records
**111 nodes across seven routes**, including **37 scoped exclusions**.

The active goal is now a complete, independently verified decoder for all
nine messages. The earlier investigation milestone did not meet that stricter
stopping condition; research continues from the archived experiments.

The latest [hidden-wheel graph bounds](notes/HIDDEN_WHEEL_GRAPH_BOUNDS.md)
require any containing cyclic step interval to be at least 40 positions wide:
one label reaches 78 distinct endpoints in exactly two graph moves. This
independently checked bound covers every interval offset without assuming
repeated plaintext. A narrower fixed-step model also has 37 independently
verified six-edge contradictions. Arbitrary nonconsecutive steps and changing
coordinate maps remain open; neither result recovers content.

The preceding map update separated synthetic hidden-wheel controls from actual
findings. An [independently reviewed variable-width overlap theorem](results/variable_overlap_proof_review_v1/review.json)
reuses the earlier connected-graph certificate: distinct words of lengths 1 to 3
with a shared one-character overlap need an alphabet of at least 81 characters.
This derivative bound does not constrain ordinary concatenation or recover text.

The latest [rank-deletion support theorem](notes/RANK_DELETION_SUPPORT.md)
excludes shared books of at most 41 ranks under every fixed alphabet order;
even independent body-specific static keys need at least 34 ranks. A separate
[historical Bacon screen](notes/BACON_ORIENTATION_SCREEN.md) rejects all 300
common classification/direction/phase settings. One classification remains
syntactically compatible when bodies choose their own framings, without
verified plaintext. Both actual results have independent checks. A proposed
[all-label hold bound](notes/HOLD_RESOURCE_DOMINANCE.md) was proved unable to
improve the existing result, so no further Eye run was needed for it.

The current [scientific direction](notes/SCIENTIFIC_RESEARCH_DIRECTION.md)
adds historical-text and language analysis alongside cryptography. The latest
bounded difference-model run was inconclusive. The
[Kalevala source screen](notes/HOMOPHONIC_KALEVALA_SCREEN.md) found no complete
matches in 76,695,872 window comparisons across Finnish and English editions
under stationary homophonic decoding. This excludes the named source/encoding
combinations, not those languages or other cipher families. The
[Newton manuscript screen](notes/HOMOPHONIC_NEWTON_SCREEN.md) also found no
complete matches in 262,768 comparisons of English and Latin alchemical texts. A
[language-informed key search](notes/HOMOPHONIC_LANGUAGE_SEARCH.md) has now
passed known-text calibration at 98.35% English and 99.18% Finnish withheld
character accuracy. Its subsequent first-eight Eye run produced no verified
plaintext; all four language/direction configurations and matched shuffled
controls are preserved. The result is inconclusive, not a language exclusion. A
[contextual repeat-symbol screen](notes/COPY_OPERATOR_SOURCE_SCREEN.md) also
found zero exact historical-source matches when one symbol may copy the
preceding character; that exclusion remains limited to the named texts/model.
The subsequent [unknown-text repeat-symbol search](notes/HOMOPHONIC_COPY_LANGUAGE_SEARCH.md)
recovered both planted operators and 99.18%/100% of withheld English/Finnish
COPY text in calibration. Its fixed Eye run produced no verified plaintext;
all candidate maps, restart scores and controls are preserved. This is further
inconclusive evidence, not a solution or a general cipher exclusion.
The [full-coverage control](notes/HOMOPHONIC_HIGH_COVERAGE_CALIBRATION.md)
now exposes all 83 symbols during fitting: all twelve fixed-seed positives
passed and eleven recovered the withheld text exactly. This addresses one
calibration difficulty gap; it supplies no new Eye plaintext.
The [letters-only search](notes/HOMOPHONIC_LETTERS_LANGUAGE_SEARCH.md)
retrained both language models after removing spaces. All twelve constructed
controls passed, with nine exact withheld recoveries; its subsequent fixed
Eye run still produced no verified plaintext. One shuffled candidate has an
invalid withheld COPY start and remains invalid. All outcomes were retained
and independently checked.

The subsequent [breadth screen](notes/BREADTH_SCREEN.md) tests three distinct
mechanisms. All 272 fixed coordinate-block settings require at least 83
codewords, and all eight bodies contradict a fixed loop-free-edge path model.
A variable-length codeword prototype passed its synthetic controls; the later
audited matcher has now been applied to Eye data as described below. These are
scoped results, not a solution.

A [Luna breadth campaign checkpoint](notes/LUNA_BREADTH_CHECKPOINT.md) now
preserves independently reimplemented phase-support, coordinate-register,
prefix-grammar, affine-block, and turtle-path checks. The requested 100-worker
campaign has completed all 100 worker returns; follow-up audits reuse existing
workers where available. Completing the campaign has not solved the messages.
Four prefix grammars remain syntactically compatible, with no plaintext. Their
[independently checked boundary diagnostic](notes/PREFIX_GRAMMAR_BOUNDARY_DIAGNOSTIC.md)
shows that the first 1 to 7 original body trigrams guarantee parse completion.
Keeping the first seven while shuffling the rest reproduces the full-leaf
selection criterion in 1,992 of 1,999 controls; this parsing lead is off the shortlist.
The latest audited follow-up excludes three additional bounded models:
third-order affine ciphertext feedback, coordinate-block phase carry, and
common coordinate permutations before block decoding. A full-size synthetic
variable-length matcher reached its search cap despite a known solution;
that result is UNKNOWN and supplies no Eye-data exclusion. The replacement
matcher now recovers all three full-size random plants and the used mappings
in two natural-text controls. Its template extension also recovers the
whole-book Finnish plant; the English comparison remains inconclusive.
After an independent audit, the on-demand-domain implementation repeated those
unchanged controls. Its [first Eye source screen](results/variable_unit_eye_source_screen_v1/COMPLETION.json)
then reached the 200,000-node cap in all four English/Finnish and forward/reverse
cases. No key or plaintext was returned; the finite source models remain
inconclusive. The decision tree separates these actual outcomes from calibration.
The [overlapping-codeword bound](notes/OVERLAP_FAMILY_BOUND.md) now covers every
fixed width and overlap: the independently checked connected adjacency graph
excludes injective codewords whose overlap covers at least half their width.
For smaller overlaps it gives an exact minimum alphabet size. The subsequent
[two-card window screen](notes/PREFIX_PAIR_WINDOWS.md) found no extra pruning
beyond the one-card fixed point in all 47 ASCII-rank windows, independently
replayed. The unrestricted-rank screen remains incomplete: 13 feasible windows,
28 transition-capped, and 6 unprocessed. A new
[fixed-hold support bound](notes/HOLD_ASSIGNMENT_PAIR_BOUND.md) has passed
independent mathematical and physical controls and a first-eight screen of
all 83 holds. An independent implementation certifies at least 20 code
positions for every valid hold, excluding supports of 19 or fewer within the
declared model. A 27-position support remains possible under this necessary
test. The full exact-assignment solver remains a small-control prototype,
while a periodic shared-map proposal stays deferred after a model-scope correction.
Independent follow-ups also exclude the joint phase/coordinate-permutation
menu and a specified lag-2 plaintext-memory model. See the latest sections
of the [checkpoint](notes/LUNA_BREADTH_CHECKPOINT.md) for exact assumptions,
counts, repairs and limits.
The [fixed-width polygram source screen](notes/HOMOPHONIC_FIXED_POLYGRAM_SCREEN.md)
has independently reproduced zero matches over 153,347,872 eligible offsets
for two- and three-character codewords in the two named Kalevala editions.

The investigation cross-checks 3,108 eyes / 1,036 trigrams against reported
game constants, preserves 27 source snapshots, and tests spatial readings,
statistics, numeric ciphers, cyclic-wheel constraints, storage packing and
construction clues. The default rebuild runs headlessly with the Python standard
library. An optional C++17 search port requires an existing compiler.

Read [the research report](REPORT.md), [experiment log](notes/INVESTIGATION_LOG.md),
[source inventory](notes/SOURCES.md), and [data conventions](data/README.md).

Open alternatives include a possible mod-101 construction/checksum and a
nonlinear permutation-action body cipher. No branch has a verified decoder.
Straight mod-83 small-alphabet models fail explicit tests. The earlier cyclic
wheel tests required identical-plaintext motif assumptions; the newer graph
bounds exclude step intervals of width at most 39 without those assumptions.
Unknown nonconsecutive step sets remain open.

## Reproduce

Python 3.10+; reference run: 3.12.10. No third-party packages or GUI required.
Run from this repository's root:

```text
python scripts/run_all.py
python scripts/verify_reproduction.py --git-snapshot
```

The first command rebuilds derived data and results offline and runs 28 tests.
Fixed parameters: 5,000 lag nulls, 300 row-shuffle nulls, 500 isomorph nulls,
20,000 checksum relabelings per null policy. Seeds and settings live in JSON.
`results/reproduction.json` records commands, Python version, and SHA-256
hashes of 55 generated artifacts and 70 archived optional audits.
The second command checks filesystem bytes and committed Git blobs. The
optional audits are preserved evidence; their notes document the required
local game files, isolated solver dependencies, or longer finite searches.

`python scripts/run_all.py --quick` is a smoke run and **replaces statistical
results with lower-resolution results**. Use a disposable checkout or rerun
the full command before interpreting or committing results.

Optional source download: `python scripts/fetch_sources.py`. Existing
snapshots stay unchanged unless `--refresh` is explicitly requested.
`data/raw/manifest.json` records URLs, revisions, retrieval times and hashes.
`.gitattributes` preserves raw bytes and gives generated text LF newlines.
Source refreshes change evidence and require a new investigation.

## Continued decoder work

The [second-anchor recovery checkpoint](notes/WEIGHTED_ANCHOR_RECOVERY.md)
preserves a full-size bound verification and a public synthetic search that
returned `UNKNOWN` after 100,000 generated children. Its independent public
post-check passed, but no key was recovered. The portable integrity command is
`python scripts/adjacent_weighted_anchor_recovery_checkpoint_archive.py`.

A new [key-free fixed-shuffle return bound](notes/ROTATION_SHUFFLE_ABA.md)
excludes seven move-to-slot operators for every initial deck under the fixed
ASCII rank book, even with repeated spaces allowed. Collapsed-space and
letters-only policies exclude 39 and 65 of the original 337 shuffles. This
is a conditional local constraint; it does not recover a shared key or text.

The [shared-key multiplier test](notes/MODULAR_SHUFFLE_EDGES.md),
[coordinate propagation for m=50](notes/MODULAR_SHUFFLE_M50_FULL_KEY.md), and
[four offset-affine proofs](notes/AFFINE_SHUFFLE_FOUR.md) independently reject
all 86 affine actions in the original 337-shuffle menu under the fixed ASCII
rank book and common-key/body-reset premises. They use every adjacent edge in
the first eight bodies and no equal-plaintext templates. The other 251 menu
actions and arbitrary affine offsets are outside this conclusion. No key or
plaintext has been recovered. Its portable byte/AST integrity command is
`python scripts/affine_shuffle_edge_four_checkpoint_archive.py`.

A separate [plaintext-memory sum bound](notes/PLAINTEXT_MEMORY_Q_SUM.md) rejects
one common function of neighboring plaintext-rank sums under Q={0,33,...,58},
including common affine copies of that book. The sum image has 76 values,
but the pooled interior Eye outputs contain 83 distinct labels. Independent
counting and three positive/one negative controls agree; each body's first
emission is exempt. Unequal coefficients, body-specific functions or phases,
and larger alphabets are outside this conclusion. No key or plaintext follows.
Its portable byte/AST integrity command is
`python scripts/plaintext_memory_q_sum_checkpoint_archive.py`.

The [plaintext-difference graph screen](notes/PLAINTEXT_DIFFERENCE_UNION.md)
retains one common function of neighboring rank differences as a possibility.
Both successor and predecessor graphs have independently verified seven-label
witnesses with no internal edge and at most 27 neighbors. This tests a necessary
relaxation; it supplies no shared inverse table, key or plaintext. The latest
checkpoint preserves calibration and actual evidence in 54 members. Its default
byte/AST integrity command is
`python scripts/plaintext_difference_checkpoint_archive.py`.

The stronger [wholeword difference test](notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md)
links all 914 rank positions through one shared inverse table. Its first-eight
run stops at the retained-proof byte ceiling after 427 search nodes and remains
UNKNOWN, with no witness, exclusion, key or plaintext. The independent check
accepts the saved UNKNOWN shape. Five fixed small controls pass independently.
The 48-member checkpoint's byte/AST integrity command is
`python scripts/plaintext_difference_wholeword_checkpoint_archive.py`.
Separate [degree and transition constraints](notes/PLAINTEXT_DIFFERENCE_CAPACITIES.md)
provide source-only candidates for stronger propagation.

The [common-zero graph constraint](notes/PLAINTEXT_DIFFERENCE_RIGID14.md) checks
fourteen rigid difference labels across all 83 possible zero labels. Its
first-eight result remains necessary nonempty after independent graph
reconstruction and complete predicate checking. Seven abstract controls pass,
including 420 literal small-case checks. This supplies no inverse key or
plaintext. Its checkpoint integrity command is
`python scripts/plaintext_difference_rigid14_checkpoint_archive.py`.

The [matching and wholebody-path study](notes/PLAINTEXT_DIFFERENCE_MATCHING_PATH_RESULT.md)
strengthens that conditional common-difference model with complete matching
and fixed-label path support. Eleven abstract controls and 16 independent
checks pass, with 2,808 literal oracle candidates. Its sole first-eight actual
attempt remains UNKNOWN after independent receipt checking, with no key,
plaintext or complete exclusion. Its byte/UTF-8/AST checkpoint command is
`python scripts/plaintext_difference_matching_path_checkpoint_archive.py`.

The [zero and rigid-class study](notes/PLAINTEXT_DIFFERENCE_ZERO_CLASS_RESULT.md)
adds exhaustive zero hypotheses, class branching, rigid quotas and directed
three-rank support. Calibration passes 31 producer and 38 independent controls
with 361,827 literal oracle cases. The first-eight actual run remains UNKNOWN
after independent checking, with no key, plaintext or complete exclusion.
Its 37-member checkpoint's integrity command is
`python scripts/plaintext_difference_zero_class_checkpoint_archive.py`.
The [neighbor-Hall result](notes/PLAINTEXT_DIFFERENCE_NEIGHBOR_HALL_RESULT.md)
adds neighborhood matching and rigid quotas. Its actual run also remains
UNKNOWN after independent post-checking; it supplies no candidate or exclusion.

The active [solve goal](notes/SOLVE_GOAL.md) adds factoradic header/BWT,
feedback and deck audits. The candidate header reading `!Fi` does not decode
the bodies. An [independent feedback review](notes/FEEDBACK_AUDIT.md) checks
the exact exclusions and shows where header-specific and two-symbol state
remain possible. A [moving-hold bound](notes/DECK_ORBIT.md) excludes the
specified small-codebook deck model without motif assumptions. The
fixed-hold model has exact conditional orbit certificates and a separate
small-alphabet solver probe. Its [one82-cycle restriction](notes/CYCLE82.md)
needs at least36 arbitrary common code coordinates without motif assumptions.
The original [arbitrary-cycle relaxation](notes/GENERAL_ORBITS.md) gives a
general bound of 18 codes on all nine bodies and stronger bounds for selected
cycle partitions. The [eight-designated-label extension](notes/HOLD_ASSIGNMENT_PAIR_BOUND.md)
now certifies at least 20 using only the first eight bodies. Its producer's
fresh same-input comparison improves the old relaxation from 17 to 20.
Unknown multi-symbol/deck state remains under study; no passing fitted table
is a recovered cipher.

Optional local build checks (never start Noita):

```text
python scripts/game_assets.py "PATH/TO/Noita" --disassemble --deps scratch/research-deps
python scripts/emulate_initializer.py "PATH/TO/Noita/noita.exe" --deps scratch/research-deps
python scripts/mechanism_probe.py --game-root "PATH/TO/Noita" --depotcache "PATH/TO/Steam/depotcache"
```

The isolated dependencies are `capstone==5.0.9` and `unicorn==2.1.4`.
The initializer emulation verifies every constructed word in all nine
branches with three coordinate inputs, stopping before unpacking/rendering.
All three named installed files match their cached Steam manifest hashes,
sizes and every chunk. The [provenance audit](notes/MECHANISM_SOURCES.md)
records empty signature sections, so Valve-signed authenticity is unverified.
Optional Z3 experiments are archived separately; the offline orbit-certificate
mode and its key-recovery controls need no third-party dependency.

An [affine-action decoder](notes/AFFINE_GAK.md) now recovers full action keys
and wholly withheld ninth streams in planted controls over fields83/101.
Its shuffled83-label translation-orbit control also recovers the coordinate
map. The Eye action codebook and plaintext remain unknown.

The [shared affine-coordinate formulation](notes/AFFINE_ACTION.md) tests
whether one hidden label map makes the aligned windows affine. A later
[exact propagation search](notes/AFFINE_COORDINATES.md) and an
[independent algebra implementation](notes/AFFINE_ALGEBRA.md) now reject all
182 multiplier branches over fields83/101, using three conditional plaintext
correspondences. This excludes the model under those assumptions. Dense
controls recover hidden coordinates; sparse matched controls remain incomplete.

Separate [rotate/fixed-shuffle](notes/ROTATION_SHUFFLE.md) and
[repeat-free byte-channel](notes/TRIANGULAR_DECODER.md) screens supply complete
reversible decoders for their specified families and planted controls. Neither
produces an Eye plaintext. The [adjacent-swap decoder](notes/ADJACENT_ROTATION.md)
recovers unknown initial orders with known position-code supervision; blind
recovery remains under study.

The [predecessor-anchor audit](notes/PREDECESSOR_ANCHORS.md) corrects the
plaintext alignment assumptions: two late motifs require an unconstrained
first action under fixed-slot permutation emission. Matching suffixes still
imply all original affine/projective ciphertext correspondences. The broader
[projective test](notes/PROJECTIVE_COORDINATES.md) rejects its declared fields
under that weaker hypothesis. A separate [collision-feedback certificate](notes/COLLISION_PERIOD.md)
excludes its numeric consecutive-code family without motif assumptions.
The [shifted fixed-hold proof](notes/SHIFTED_HOLDSWAP.md) still rejects its
common-reset model after removing the entry-action equalities. An independent
[return-graph check](notes/ADJACENT_CODEBOOKS.md) excludes the adjacent-swap
model's contiguous0..26 rank alphabet; the specified ASCII alternatives remain
possible under this necessary test.

The [pure bit-vector adjacent model](notes/ADJACENT_BV.md) and
[alternate backend](notes/ADJACENT_BACKENDS.md) recover a blind11-card key
and wholly withheld ranks. Both time out on the83-card matched positive;
the [stochastic search](notes/ADJACENT_ORDER_SEARCH.md) also fails its
calibration. These results justify no Eye key or cipher exclusion.
The [linked return filter](notes/ADJACENT_RETURN_DOMAINS.md) retains the
other declared alphabets even after linking all observed consecutive returns.

Three [fixed-hold marker/reset alternatives](notes/HEADER_PHASE_HOLDSWAP.md)
still reject every hold under the162 training suffix equalities. A separate
[prefix-reversal decoder](notes/PREFIX_REVERSE.md) has a blind11-card positive
and an unconditional short-return exclusion of its declared ASCII alphabet.
Its [history invariant](notes/PREFIX_HISTORY.md) gives two single-equality
contradictions for the broader selected-to-last, tail-preserving family,
allowing independent reset decks and arbitrary rank alphabets. These latter
contradictions require the stated matching-action hypotheses; matching
ciphertext patterns alone do not prove them.

The [lazy adjacent-key search](notes/ADJACENT_LAZY.md) exhausts its blind
11-card calibration and identifies one complete relative key, correctly
decoding all31 held-out ranks. Bounded83-card calibration searches remain
unknown. The [prefix reversal/right-one screen](notes/PREFIX_RIGHT.md)
retains necessary rank assignments; these do not recover any deck key.
An optional [local book-text assessment](notes/LORE_CRIBS.md) rejects its
frozen English excerpt pool under the stated character/prefix assumptions.
It supplies no Eye plaintext and does not rule out other source material.
The broader [all-English-cell pool](notes/LORE_ALL_TEXT.md) retains some
binary prefix matches, but lacks the three distinct next characters needed
by each required three-message branch under the same cipher premise.

The [longer right-reversal returns](notes/PREFIX_RIGHT_RETURNS.md) retain
nonempty necessary domains. [Latent child constraints](notes/ADJACENT_LOOKAHEAD.md)
pass independent small-key controls but leave the83-card plant unresolved
and increase runtime. The [corrected Lumikki source proof](notes/LUMIKKI_ALIGNMENT.md)
uses only14 retained character equalities and no reset/prefix premise; its
frozen Finnish story excerpts fail that condition. None recovers Eye text.

The [whole Finnish archive screen](notes/WHOLE_FINNISH_SOURCE.md) tests every
contiguous excerpt under four fixed character normalizations, including
paratext. All 152 prefix-supported first-trio assignments fail the corrected
suffix equalities. This finite rejection depends on its character and common
reset premises and supplies no source identification or Eye plaintext.

A [local fragment screen](notes/ADJACENT_LOCAL_GRAMS.md) instead compares
the deck rule's directly generated repeat pattern with eight-character
fragments from all 3,706 game English records. Both frozen normalizations
give zero matches under the literal numeric map. Default replay verifies
the archived evidence and controls; optional local verification recounts
the source pool. This supplies no plaintext or general language exclusion.

The separate [local map-family archive](notes/ADJACENT_LOCAL_FAMILY.md)
tests 114 ordered maps against those same pools. Fourteen compatible pairs
occur at twenty offsets. Fixed maximal context rejects nineteen occurrences;
the remaining short record adds only three distinct outputs and has no left
context. Its offline replay and optional exact-source regeneration preserve
that limited capacity result; no intended phrase or global key is selected.

The [path-failure certificates](notes/ADJACENT_NOGOOD_SUPPORT.md) allow an
[online candidate filter](notes/ADJACENT_NOGOOD_SEARCH.md) to omit previously
disproved assignments under a frozen rank prior. Independent literal-key
enumeration verifies the filtering. Its bounded83-card calibration still
finds no key; skipped recursions change how far the visited-node budget reaches,
and the concurrent timings do not establish a throughput improvement.

A [native fixed-prior port](notes/ADJACENT_NATIVE.md) reproduces the Python
search and its counters, with about 16 times lower elapsed time in one isolated
83-card comparison. An [exact prefix-state inverse](notes/ADJACENT_PREFIX_STATE.md)
allows inference to begin where a copied prefix ends. Its separate10-million-node
calibration still finds no state or key; the default replays the archive without
a compiler. These changes improve the available tools without establishing
83-card recovery or an Eye decoder.

The separate [100-million-node full-training calibration](notes/ADJACENT_NATIVE_LONG.md)
also remains unknown, with no candidate and at most 51 assigned cards. Its
unchanged engine, frozen public input and final output replay offline. This
bounded failure leaves the full-size recovery gate unresolved.

Two finite proofs narrow other declared models. The
[piecewise wheel test](notes/WHEEL_PIECEWISE.md) rejects all 436 choices with
zero, one or two interior action-error boundaries under its aligned-window
premise. The [sparse collision-trio proof](notes/COLLISION_SPARSE_TRIO.md)
rejects the specified numeric collision rule for Q={0,33,...,58}, without
repeated-plaintext assumptions. Neither proof identifies the actual cipher.

The [future-card move bound](notes/ADJACENT_HIT_BUDGET.md) passes independent
complete-key checks, but its 83-card calibration remains unknown and costs
about 3.2 times the baseline. Its joint budget contributes no rejections in
that run. An [equivalent second-output anchor](notes/ADJACENT_SECOND_ANCHOR.md)
retains all training equalities and also finds no key at its fixed 100k-node
cap. Their proof controls and saved attempts replay in the default rebuild;
neither establishes an Eye decoder.

The [normalized-alphabet bound](notes/ADJACENT_NORMALIZATION.md) excludes62
of the114 consecutive-letter maps under each declared text normalization.
It needs the same map across the first eight bodies, but no common reset or
motif assumption. Fourteen of20 local offsets, including the sole maximal
context pass, fail this global extension condition. Six local offsets and
the original ASCII map remain possible under this bound. The separate
[partial-crib archive](notes/ADJACENT_PARTIAL_CRIB.md) preserves five matched
eight-rank calibration attempts; all remain UNKNOWN with no recovered key.

The [prefix capacity archive](notes/ADJACENT_PREFIX_CAPACITY.md) preserves
the complete English and Finnish24-character scans. English gives zero
matches under its52 retained maps. Finnish gives one local match among
196,626,756 cases; independent counting agrees, and that fragment fails
at the next output in all three first-family bodies. Its map also fails
the shared normalized-alphabet return condition. These finite source tests
recover no Eye plaintext or key.

The [coupled return filter](notes/ADJACENT_PAIRED_RETURNS.md) preserves
correlations between two Eye symbols. Tiny exhaustive controls show it is
stronger than separate return filters. Its first-eight test removes one
possible rank under the contiguous30 prior and excludes no additional
family. Shared-prefix domains are already identical, so merely joining
those variables cannot strengthen this propagation fixed point. Global
deck consistency and the Eye plaintext remain unresolved.

The [guarded return test](notes/ADJACENT_GUARDED_RETURNS.md) keeps the observed
two-gap rank relations together inside all 414 existing consecutive-return
windows. Small complete-deck examples prove this strengthens the previous
filter, but the actual four surviving priors gain zero reductions. An
independent reconstruction verifies all 5,384 applications and final masks.
No additional exclusion, key or plaintext follows.

The [guarded paired return test](notes/ADJACENT_GUARDED_PAIRS.md) keeps those
same two-gap relations inside all 34 existing two-card windows. A complete
five-card control proves a further strengthening, preserving its one valid
solution. The first-eight Eye run again removes zero ranks across all four
surviving priors; independent reconstruction agrees on all 5,384 applications.
The archived result adds no plaintext or model exclusion.

The [seeded frontier calibration](notes/ADJACENT_SEEDED_FRONTIER.md) uses
known positions in a partial key to look several events ahead. Complete small
controls preserve every valid key and prove stronger pruning, but both frozen
83-card trials stop at 100,000 nodes with no candidate and no extra token
removals. The full-size recovery gate remains unmet.

The [global seeded calibration](notes/ADJACENT_GLOBAL_SEEDED.md) carries
future supports into shared rank classes and caches their exact calculation.
Its single frozen trial records substantial pruning and cache reuse, but
still reaches 100,000 nodes with no key. Independent configuration checks
pass; no Eye inference or ninth-message prediction is admitted.

The [written-video audit](notes/VIDEO_WRITTEN_SOURCES.md) covers FuryForged's
accessible description and a bounded public comments page. It finds no
verified developer clue selecting an Eye operation. The narration remains
unavailable; no claim about its complete contents is made.

The [future-rank calibration](notes/ADJACENT_HYBRID_RANK.md) branches on a
future rank only when it has fewer choices than the selected card. Its one
frozen full-size trial exercises this decision but stops at 100,000 nodes
without a candidate. Independent checks pass; the key and withheld-message
recovery gate remains unmet.

The [language-conditioned calibration](notes/ADJACENT_LANGUAGE.md) uses a
Finnish character model and exact shared-key transitions. Complete tiny
controls pass, but its single 83-card beam trial returns UNKNOWN after
pruning leaves no candidate. The private key and ninth message stay outside
inference; neither the language recovery gate nor the earlier random-rank
gate passes. This supplies no Eye plaintext or language identification.

The separate [block traversal comparison](notes/ADJACENT_LANGUAGE_BLOCK.md)
keeps that model, fixture and resource limits fixed. It visits four message
path positions per turn, counting shared skips without refilling the turn.
Tiny exact-key controls pass; the sole full-size comparison still returns
UNKNOWN with no candidate. This uses an already tested fixture and provides
no new blind calibration or Eye decoding.

The [bestfirst comparison](notes/ADJACENT_LANGUAGE_BESTFIRST.md) replaces beam
truncation with an integer language bound and a priority queue. Independent
small-key and full-model checks pass. Its sole comparison on the same fixture
reaches 100,000 generated children with no candidate, having popped states
only through the sixth scheduled edge. The bound is too weak for this test;
the key and withheld-message recovery gate remains unmet.

The [native suffix-bound kernel](notes/ADJACENT_LANGUAGE_SUFFIX_KERNEL.md)
tracks one physical card through future observations and deck operations.
Its tiny independent audit checks all 4,226 saved cells and 216 complete
keys. The separate full-size extension is recorded below; all nine Eye
messages remain unsolved.

The [tiny physical suffix BestFirst integration](notes/ADJACENT_LANGUAGE_SUFFIX_BESTFIRST.md)
also passes independent checks of all 216 complete keys and the fixed cap
cases. Its first returned keys minimize the integer objective on those tiny
cases. Those controls establish tiny-case correctness.

The [full-size suffix comparison](notes/ADJACENT_LANGUAGE_SUFFIX_FULLSIZE.md)
independently checks all 922 saved rows and 240,138,588 cells. Its sole search
on the same Finnish fixture reaches 100,000 generated children with no
candidate, having popped states through layer 18 versus the earlier six.
The recovery gates remain unmet. The large table and gzip stay outside Git;
a clean clone verifies the archive but cannot reproduce mapped search alone.

The [guarded pair Boolean table](notes/ADJACENT_LANGUAGE_PAIR_BOOLEAN.md)
also passes an independent check of all 24,686 slices. Its 21,328,704 bytes
are preserved directly in Git. Small controls verify the assigned-head
filter, but demonstrate no pruning or search improvement. The separate
archive check validates bytes and provenance without replaying the numerical
proofs. No plaintext or Eye mechanism has been recovered.

The [F plus Boolean-filter comparison](notes/ADJACENT_LANGUAGE_PAIR_SUFFIX.md)
reaches the same 100,000-child cap and popped layer 18 as F alone. The filter
rejects zero branches and recovers no candidate. An independent check covers
the saved prefixes and scalar reads; it does not replay the whole heap.
Its archive preserves the result and sources while reusing the tracked G table.

The [weighted tiny and actual pair checkpoint](notes/ACTUAL_WEIGHTED_CHECKPOINT.md)
preserves a separately verified small weighted-bound test and an eight-message
Eye test. The Eye test's eight root relations add no restriction beyond the
first symbol's allowed ranks. Their abstract factors admit an assignment,
which supplies no physical key or plaintext. The small weighted test improves
its bound on some prefixes; usefulness at full size remains unmeasured.
The archive checker verifies 70 preserved files and a separate 21 MB table
without rerunning the experiments.

The [additional source review](notes/EYE_SOURCE_UPDATE_20261003.md) records
conditional community results and unresolved provenance. It yields no fixed
generating rule or verified Eye key. The full contents of the supplied
FuryForged video remain unavailable here.

## Workspace

| Path | Purpose |
|---|---|
| `data/raw/` | Unchanged evidence, revisions and provenance |
| `data/derived/` | Lossless rows, coordinates, trigram membership, source audit |
| `scripts/` | Reproducible extraction and competing-hypothesis experiments |
| `results/` | Findings, nulls, witnesses and CSV spatial data |
| `tests/` | Roundtrips, coverage, positive controls and algebra certificates |
| `notes/` | Original objective, assumptions, failures and remaining work |

This workspace began empty on 2026-10-01 on `main`, with remote
`https://github.com/vycdev/NoitaEyePuzzle.git`. Research is periodically
committed and pushed without rewriting history. Starting overview:
<https://noita.wiki.gg/wiki/Eye_Messages>.
