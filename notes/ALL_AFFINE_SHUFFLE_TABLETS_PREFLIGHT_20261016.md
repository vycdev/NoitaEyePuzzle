# Fixed affine shuffle / arbitrary-card tablet cribs60

Status: completed Tier1 NOTHING for all82 multiplier classes/24 exact sources.
Root owns this note, scripts/tier1_all_affine_tablets.py and
results/tier1_all_affine_tablets_20261016/. No concurrent implementation.
Tier1 exact crib propagation, local budget ends2026-10-16 11:30UTC,
actual cap300s; global deadline October17 05:46:59UTC unchanged.

Test the whole constant-affine-shuffle model on the unchanged24 current-English
tablet first98-character L/S passages. ANY initial83-card order D, distinct
nonzero per-letter cuts, common reset/c0metadata/c1text/header15carry. Emit
D[f_p], rotate by f_p, then pull Q_a(i)=a*i mod83, for every a=1..82.
Coordinates are sum(a^k*f_p[k]); equality of cards gives exact homogeneous
linear equations overF83. Preserve every cut/card inequality; no completion,
fitting, optimization, keyword/format/source expansion or language scoring.

This includes every constant offset Q(i)=a*i+d under the universal no-repeat
rule: set h=-d/a and E(x)=D(x+h). Then E'(x)=E(a*x+f_p+d/a), and the emitted
D[f_p]=E'(0). Absorb d into b_p=f_p+d/a and arbitrary E0. Thus82 multiplier
classes, not6806 independent choices. Nonzero b excludes the immediately
repeating rank. This explicit universal guarantee is the model restriction;
observed no-repeat alone could permit a zero action used only at event0.
No equivalence of same-order/inverse multipliers is assumed. Nonlinear books
and translations of the initial origin are already included. No mod101 or
automatic all-isomorph/flatness claim. Plaintext inventories are exactly59's
EN27/FI30/EN31/FI34, not an83-character alphabet.

Non-overlap:12 tested a=3 with312 SHORT cribs;59 tested a=1 on these24 long
sources.58 allowed independently varying letter multipliers but only eight
fixed card books. Earlier all82 tests used fixed ASCII rank books/body clocks.
Transfer all24 a=1 failures from59. For a=3, transfer old12 G24 single failures
only when a long source begins with that exact old source. Do not rerun them.
Every other multiplier/source combination is new under this ANY-D model.
No restart of the stopped hidden-coordinate fitter or claim of a new cipher.

Before actual access, four new public given-key cases: a=2,3,41,82 respectively,
seeds60300..60303, firstfour fixed long sources, four small inventories,
arbitrary nonaffine decks and distinct nonzero cuts. Same fixed tail as59,
"THESE ARE THE SECRETS" repeated16 times with spaces, normalized L/S; target
starts with source first24 then tail under a fresh common reset. Compare
literal83-card updates to scalar weighted coordinates, including headercarry;
check exact active ratios/observed card coordinates up to scale, correct
conditional letters, unknowns and recovery after gaps. Usefulness requires
>=24 novel tail letters AND >=8 contiguous in3/4 cases; no threshold/seed/tail
tuning. Zero blind/full-key recovery credit. Also check the d-to-zero offset
alias using literal card updates, for all83 offsets in each public case.
If usefulness fails, no actual run.

For an actual surviving partial system, decode allnine with a^-t phase factors,
nullable arrays and exact source/shared-prefix masking; never join gaps.
Read all uncribbed spans. Higher-dimensional feasibility remains UNKNOWN,
dimension1 gives only an active partial witness. Substantive readable uncribbed
text triggers immediate Tier2 notice; compatibility/isolated words do not.
No free action/card assignment or full reencryption claim. Check contradiction
certificates by weighted plaintext intervals between equal ciphertext cards.
All conclusions retain the exact source/frame/action assumptions. After this
finite whole-multiplier test, leave this affine route rather than add variants.

Exact input allowlist, besides instructions/IDEAS/map and12/13/54/58/59 notes:
- scripts/tier1_long_additive_tablets.py,11848B,SHA256
  3d77609621b30e17a7022c9abf04efb2af2855e1cc0b67eab5954f1c8bb22376,
  pure loader/span utilities/constants only, never old actual/controls;
  scripts/tier1_unshuffled_deck_cribs.py,47756B,SHA256
  2aef22c4657f9e29c2a7dd59fb4d390c817d52751e9d0d92c39480b11f02ae54,
  pure rowspace/analyze only with an explicitly supplied weighted coordinate
  compiler; no on-disk source changes or historical run.
- results/tier1_tablet_affine_20261016/generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86.
- results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json,400837B,SHA256
  192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3.
- results/tier1_arbitrary_letter_cuts_20261013/{MANIFEST,RESULT}.json metadata;
  generated/TRIALS.jsonl.gz,261289B,SHA256
  b90514860db919863e19ecea40f1131afcde87746c139198290c14851cfc4b3b,
  old G24 single status records only.
- results/tier1_long_additive_tablets_20261016/{MANIFEST,PREPARE,TRIALS,RESULT}.json
  metadata only; inherited a=1 statuses, not actual reexecution.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
  only after new preparation/controls pass. Allnine exposed.

No private fixture/scratch/truth, broad raw/result scan, run_all, retired P83,
network/login/download, posting, new thread, Tier2 freeze/reviewer/map node.
Compact artifacts and exact pins; bulk source/model/trace packets ignored.

## Outcome and exact scope

Preparation finds1968 multiplier/source classes. All24 a=1 cases transfer
from59; no a=3 long source begins with an impossible old12 G24 prefix. Thus
1944 new classes proceed, with no old cipher trial rerun or source expansion.
Four fixed small inventories are membership aliases on these current-English
source texts;7776 new membership opportunities are not independent data.

Allfour fresh public controls pass the unchanged usefulness gate. They recover
the active partial cut/card ratios up to scale and117/129/127/172 correct
uncribbed characters, longest spans11/8/15/15.1,378 literal83-card state checks
and332 offset-alias checks pass, alongside identity(a=1) coordinate agreement
with the preserved additive compiler. Orders82/41/41/2 are exercised;59 supplies
the prior order1 baseline. No full83-card or blind-key recovery is claimed.

The sole actual run at10:34UTC completes in9.125s. All1944 new classes force
an active cut to0.1943 have observed dimension0; a=82/T015 has dimension1 but
still forces A to0. None reaches a partial surviving model, shared-member
continuation or reading stage. Zero plaintext, free entries, whole-message
reencryption or SIGNAL. All24 a=1 statuses remain inherited with originalscope.

The root check directly verifies1944 certificates/26,838 weighted equal-card
interval terms, without importing the historical solver. Their compact proof
stream is369,036 bytes. ZERO_REPEAT_CHECK adds a scope clarification: every
forced-zero letter occurs at a noninitial event whose observed adjacent cards
differ. Thus its zero action predicts a repeat contradicting the wire; a zero
action permitted only at event0 cannot rescue any new case. These1944 proofs
do not actually need cut injectivity or a blanket nonzero-cut axiom. The
predeclared result is unchanged; this is interpretation of the checked proof,
not a second experiment, source variant or independent Tier2 review.

Together with59, the exact24 long tablet openings fail the complete fixed
affine-shuffle/cut family with arbitrary initial card order and the declared
hold-excluded cuts. Constant shuffle offsets reduce algebraically to the82
tested multiplier classes. This is NOT an exclusion of independently varying
letter multipliers, nonaffine shuffles/GAK/XGAK, arbitrary plaintext or other
reset/header rules.58's four rank-failed free-affine combinations remain open.
The English wording is current localization with October entity references,
not authenticated October plaintext. No novelty, selection or p-value claim.

Leave this affine/source route after the completed whole-multiplier test.
Do not add source formats, clock phases, cut palettes, offset menus or seeds.
The header-as-literal-left-book Chaocipher proposal was checked read-only:
no exact tuple found, but it changes41's initialization/framing on the branch
already selected to leave. It is deferred, not excluded or forbidden by a
new user-approval rule. Zero experiments/result credit for that proposal.

Reproduce with Python3.12 and exact pinned caches in a fresh owned result path:
scripts/tier1_all_affine_tablets.py prepare, controls, actual, manifest with
--out FRESH_OWNED_PATH. Original deadline guards remain. Proof checks use
scripts/check_all_affine_tablet_certificates.py and
scripts/check_affine_zero_repeat_witness.py with OUT bound to that same fresh
path. Main/supplement manifests pin sources, proof/interpretation receipts
and ignored bulk packets. No rerun or new map node is needed here.
