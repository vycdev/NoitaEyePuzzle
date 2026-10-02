# Bestfirst comparison with integer language bounds

The sole full-size comparison reached its fixed 100,000 generated-child cap
without a key. It returned UNKNOWN while expanding an observed parent.
The independent postcheck passed, but the language recovery gate remains
UNPASSED. All nine Eye messages remain unsolved.

## Hypothesis and objective

This continues the declared 83-card rotation-and-first-pair-swap hypothesis,
with one shared physical key, independent message resets and folded Finnish
mapped to ranks SPACE=0 and A-Z=33..58. The fixture and model are inherited
from [the language experiment](ADJACENT_LANGUAGE.md). They do not establish
that the actual Eye messages use this mechanism, language or codebook.

For a reduced positive rational probability a/b, the integer arc cost is
`d = floor(log2((b/a)^64))`, computed with integer powers and comparisons.
The true rational negative log2 cost lies in `[d/64,(d+1)/64)`.
The search minimizes the sum of d, weighted by message occurrences. This
quantized objective differs from exact rational MAP and the earlier binary64
likelihood/tie order. No equivalence or unique-key claim follows.

The compressed language machine retains the longest observed suffix of
length at most three, starts at BOS `^^^`, and adds no EOS event. For each
history and remaining length, a backward table U minimizes integer cost
over unrestricted future text. A partial physical state has bound
`g + sum_message U[remaining_length, actual_rolling_history]`.
Each message contributes once; shared trie edges already weight incurred
cost by their occurrence count. U ignores future card equality and return
constraints, which makes it optimistic and can leave large early plateaus.

## Completed preparation and independent checks

Each producer and auditor was frozen before its admitted action. These are
saved completed proofs, not computations rerun by archive validation.

| Stage | Independent completed check | Limit |
| --- | --- | --- |
| Small bound kernel | 18 contexts and 7,290 declared word rows, exact probability/cost/suffix minima and enclosures | Toy language only; malformed-input and mutation runtime checks are producer captures/source review |
| Full saved model and U | 3,138 states, all 84,726 exact probability/transition/floor arcs and all 429,906 Bellman cells for lengths 0..136 | Saved-row equations; no raw-corpus reconstruction or independent compiler rerun |
| Tiny bestfirst integration | All 216 literal physical keys, survivor counts 18/12/72/18/0 and 415 saved state-bound/enclosure/consistency checks | Whole heap, cap counters, mutation runtime and runtime stale-goal activation are not independently replayed |
| Full-size postcheck | Public topology/progress, exact configuration/bindings, candidate absence and accounting/capture shapes | No full heap, policy-optimality, attempt, counter or timing reconstruction |

The saved full table is 14,755,872 exact UTF8 bytes; the tiny integration
controls are 2,073,866 bytes. Their complete contents are preserved as opaque
payloads in the archive, rather than replaced by proof summaries.

## Queue and resource policy

The pure engine detaches the six public values and integer machine/U arrays.
Its continuation identity includes assignment/inverse, actual frontier decks
and histories, used-rank bookkeeping and scheduled layer; incurred cost is
kept separately for lowest-cost deduplication. The queue orders by bound,
negative layer, full continuation identity and insertion serial. Improved
costs may reopen identities; stale records are skipped before goal handling.

The candidate is the first fully bijective nonstale key popped, fixed before
any truth read. Without cap loss this can minimize the integer objective,
but it need not recover the planted key or select a lexicographic plateau
minimum. Every attempted observed child and unseen-tail permutation consumes
the shared budget before invalidity/deduplication. Stopping mid-parent is
UNKNOWN even if goals are queued; a finished exact-cap parent can still allow
a later goal pop. There is no width truncation, time threshold or incumbent
score pruning.

Detailed bound snapshots are limited to 20 pops and 20 advances. The heap
retains compact state/priority records, not per-message diagnostic dictionaries
for every queued child. Tiny captures include eight resource cases and fixed
reopen/dedup/stale-prefix checks. Stale-before-goal ordering is source-checked;
no runtime stale-goal activation is claimed.

## Sole full-size comparison

The wrapper uses the already consumed first-eight fixture: 914 events in
canonical east1/west1 through east4/west4 order, with 909 distinct trie edges.
All 83 labels occur. The same fixture was previously used by BFS and block
beams; this is a separate comparison after those failures, not a fresh blind
calibration. No model, paragraph, key seed, codebook or cap was changed.

The sole command exited 0 synchronously, chunk `56aa96`, with no session.
Its saved result is UNKNOWN, `generated_child_limit_mid_observed_parent`,
with candidateNone and no complete candidate. Captured telemetry is:

| Captured quantity | Value |
| --- | --- |
| Generated children, all unseen-card attempts and valid observed children | 100,000 |
| Heap pops / observed states expanded | 4,396 |
| Maximum popped scheduled layer | 6 |
| Pending heap entries | 95,605 |
| Best-cost identities | 100,001 |
| Goals popped / assigned-card attempts / invalid children | 0 / 0 / 0 |
| Total seconds / inference seconds | 5.229765299940482 / 5.065705799963325 |

The sole independently frozen postcheck exited 0, chunk `b96a2c`. It passed
saved public configuration, topology/progress and record-accounting checks.
There was no candidate for public literal validation or conditional private
validation. Private key/plaintext and all 113 ninth events remained unopened;
raw corpus and count inputs were not read by this trial/postcheck.

Different intermediate states and objectives prevent comparing six popped
layers with the older beams' 35/30 layers as equal coverage or measured
speed/recovery benefit. This result supplies no language/cipher exclusion,
Eye key or plaintext. Both historical random-Q and language gates are unmet.

## Immutable records

| Record | SHA256 |
| --- | --- |
| Full model table | `522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9` |
| Full model audit | `e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3` |
| Tiny bestfirst audit | `8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa` |
| Trial recipe | `9ad9081341159d344727bae61823e033fd13a997795ef90e286458eae40a5d17` |
| Prospective postcheck freeze | `f7f8f114a00a4a7e9a0480d7268cb86b98fccaca0e11c49a4c86a014d3f649dc` |
| Trial STARTED | `99736970a293b83a050f6c9a50a017eb6ee9649e01b8d49877dcb1f0d1834771` |
| Trial result | `7485f82125b275f31148de8c2c16d20860cf7bd39b3528c6951544dfb58fb239` |
| Root terminal record | `122d10cbd1e8505222d9cfb6e54344b3f4a3d41c05508fe7c43167b230cf0214` |
| Independent postcheck | `a10ba87c39d96eac05dff47ca1d88d4b8508c2444f7a1e72b93fdf5aad586ab0` |

## Offline archive scope

Optional39 stores 65 new exact UTF8 source/evidence members and inherits 32
members from optional37 and 16 from optional38 through unchanged pinned
archives. The sets are disjoint; old payloads are not duplicated. Nine root
review/admission/terminal helper sources are included and their saved SHA
fields resolve to exact members. Private/raw data remain commitments only.
The known raw repository snapshot and deterministic protocol/seeds could
reconstruct the fixture in principle; this default does not do so.

Run `python -X utf8 scripts/adjacent_language_bestfirst_archive.py` from the
repository root. The default reads exactly the own archive and optional37/38,
checks byte lengths/hashes, AST-only Python syntax, small metadata, exact
configuration/bindings and completed proof/result provenance. The large
model, controls and inherited public/count JSON payloads remain opaque.

Default imports or executes no captured producer/auditor/helper, regenerates
no probabilities/costs/transitions/U, fixture or controls, creates no physical
key hypotheses, and replays no numerical proof, queue, attempts or timing.
It exposes no compiler/trial/freeze/retry mode. Saved numerical proofs remain
saved proofs; the recorded UNKNOWN and UNPASSED recovery gate remain fixed.

Root's exact-three-read/import/captured-source-AST guard passed and blocked
JSON parsing of the five protected input/numerical payloads. All 28 existing
repository tests passed. The prior 55 generated and 38 optional artifacts
kept their exact bytes; the inventory adds optional39 and its default command.
The complete pipeline was not repeated.
