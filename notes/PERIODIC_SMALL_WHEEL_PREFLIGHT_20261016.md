#80 small-alphabet keyed output wheel, arbitrary shared clock key gate

Status: Tier1 preflight October16,2026 before control/actual computation.
Root owns this note, scripts/tier1_small_keyed_wheel.py and
results/tier1_small_keyed_wheel_20261016/. Read-only overlap helper owns NONE,
reads instructions/IDEAS/map, HEAD_FEEDBACK_SWAP, AUTOKEY_HEADER_STATE notes
and scripts/tier1_periodic_mask_gap.py source only. Root additionally inspected
REPORT's scoped table/notes/AFFINE_ALGEBRA and AFFINE_COORDINATES. No concurrent
implementation. Local deadline15:00UTC, actual cap60s; hard window unchanged
October17 05:46:59UTC. No fitted unknown coordinate/key optimizer.

## Original direct-decryption proposal

One retained uppercase lore word fixes numeric-mixed83 output order B, as in
68/78: stable-unique NFC-uppercase ord(ch)%83 followed by unused labels ascending.
Only LUMIKKI/KOLMISILMÄ/NOITA/SAMPO/KALEVALA/VÄINÄMÖINEN/ILMARINEN/LOUHI.
Let R=B inverse. Canonical EN27/FI30/EN31/FI34 plaintext rank p, with SPACE
after letters. Same word repeats as FI29 letter ranks k_t in0..28. Encode
q_t=q_(t-1)+1+p_t+k_t mod83, output B[q_t]. Since1+33+28<=62<83, all steps
are nonzero and adjacent outputs differ. No P83 inventory, word dictionary,
hash/RNG, affine position prekey, phase/seed/formula/direction menu.

c0metadata/c1text/header15carry, common mask phase0 atc1. Unknown common
initial q may be derived from the first guessed plaintext character; later
inverse p_t=R(c_t)-R(c_(t-1))-1-k_t mod83 is independent of that scalar.
Same plaintext/key phase induces a fixed R-conjugate translation, not automatic
agreement with every observed isomorph or mod101/flatness. This is a guessed
cyclic-deck/Vigenere-style adaptation, not authenticated Noita cryptography.

## Stronger necessary gate, before literal key/crib trials

RELAX the particular mask to ANY shared position-dependent additive key K_t
in Z83, with arbitrary per-message initial coordinates. For t>=2,
delta_m,t=R(c_m,t)-R(c_m,t-1)=p_m,t+K_t mod83 (absorb1 into K).
At the same clock position, all message deltas must therefore fit in one
cyclic interval of N consecutive values, regardless of K_t/primer/letter order.
Use only t17..98, allnine present and both endpoints wholly after header15.
No isomorph/plaintext-equality assumption, period restriction or source guess.

For nonempty S subset Z83, its minimum containing cyclic interval has size
83-max_circular_gap(S)+1, singleton size1. Independently enumerate all83 starts
to verify it. Compute all82 columns for EACH fixed B; keep the maximum required
size, first column on ties. If >34, that B fails EVERY shared K schedule for
every fixed consecutive27..34 codebook. One certificate suffices; all82 column
widths make coverage explicit. This does NOT exclude arbitrary unknown B,
sparse/nonconsecutive letter codes or different per-message key phases.

Old A58/REPORT's >=66/>=65 result covers straight numerical-label coordinates
with affine feedback; mixed output wheels are expressly outside its scope.
Do not transfer it to word B without this new coordinate-specific test. Old
periodic-mask-gap used a retired complete82 plaintext inventory/mod82 rank mask,
not this dense small alphabet; its lack of readable text is not an exact alias.
This gate can reject all key schedules for the eight fixed nonlinear books,
rather than adding a finite word-mask slice or another statistical reading.

## Controls, conditional continuation and stopping

Four public seeds80300..80303, inventories EN27/FI30/EN31/FI34. Random complete
output orders, random initial coordinates, nine declared text lengths
98/102/117/101/136/123/118/119/113 with known15/24/20 shared plaintext starts.
Random shared K_t constrained to0..82-N, step1+p+K_t always1..82. Literal
rotated-list versus numeric encoder/inverse agree on every character/state;
whole known-key text re-encrypts, no adjacent repeats. Every tested column must
have min interval<=N and both interval algorithms agree. Check boundary sets,
all singleton/pair subsets, full set, and one deliberately too-wide pair.
These are correctness controls, not blind/full key recovery. Stop on failure.

Only after PASS read actual allnine. If all eight B fail, stop with exact
column certificates and0 literal masks/primers/cribs/reading arrays/plaintext.
If a B survives, test ONLY its original fixed FI29 periodic word mask above:
reject invalid dense p on E1 suffix before further messages; keep invalid
positions. Enumerate first p0 in that fixed inventory to derive complete
common primers, check allnine, read every valid diagnostic/full output and
ordinary full-text re-encryption only for all-valid strings. No keyword/phase/
scalar sweep beyond that analytically identified first-character ambiguity.
No SIGNAL from interval compatibility or isolated words. Actual stage receipt
checker uses83-start enumeration/canonical labels, not the gap implementation.

## Exact input allowlist / preservation

Context: exact files above/AGENTS/IDEAS/SOLVE_GOAL/map/this note. Source-only
78 pure books/sha plus WORDS constant can be AST reused from
scripts/tier1_lore_fixedhold3.py,12947B,SHA256
997f5a3554dd20d627867dc9556874e3c58688106b5f721d732111631e318ea3;
never old workflows. No source/fixture/key cache needed for random controls.
Only actual payload data/derived/messages.json,834847B,SHA256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
after controls PASS; allnine historically exposed/no holdout.

No private/scratch/truth/broad scans/run_all, downloads/logins/posts/new app
threads. Tier1 no freezes/reviewers/map entries/p-values. Immutable source/
receipts, ignored generated bulk pinned with regeneration. Daily ledger/brief
README as material, map build/test/staged artifact budget, commit/push.

## Outcome - October16 14:06UTC

Controls PASS before Eye access:4108 round-trip events,328 column tests,
3486 singleton/pair checks,3 boundary/full-set checks and36 independently
offset initial streams. These are correctness controls, not key recovery.
One actual completed in0.016s. All eight fixed output books FAIL the stronger
ANY shared clock-key gate. Maximum required interval sizes, in the declared
word order, are71/72/69/70/69/69/69/71; all exceed34. Their first maximizing
columns arec95/c95/c95/c95/c69/c35/c69/c95. All endpoints are after header15.
Root's independent83-start enumeration verifies656 column minima and5904
coordinate differences.0 literal-mask/primer/source trials,0 reading arrays,
0 fitted solvers and no SIGNAL. Other output orders, sparse codes and different
per-message schedules remain outside this result. No word/phase/primer expansion.
See results/tier1_small_keyed_wheel_20261016/INTERPRETATION.md for reproduction.
