#108 word-keyed swap-or-not action bank

Status: completed Tier1 NOTHING, October16 18:27UTC. The pre-input rule is
retained below; the executed outcome and limits follow at the end.
Root owns this note, scripts/tier1_swap_or_not_literal.py and
results/tier1_swap_or_not_literal_20261016/. Read-only helper owns NONE.
Local stop19:25UTC; overall October17 05:46:59UTC remains unchanged.

## Selection107 and source distinction

107 checked header-as-text versus header-as-initializer without opening any
new Eye values. Any uniquely replayable common-reset text-header model
defines F_K(H)=the state reached after replaying H. Starting the same body
actions from F_K(H) gives an indistinguishable opaque-header model. Identical
headers imply equal body-entry states only when H/common key/phase alone
determine initialization; c0/additional randomness can break that premise.
Observed isomorphs do not themselves establish identical plaintext actions.
No general discriminator follows without a specified initializer or known
plaintext relation.99 still rejects only its exact KSA/faro construction;
no99 initialization menu was reopened. The historical A40 decision was read:
COAN supplies no established additional key, so no new hash/seed trial.
An external search resurfaced the already inspected hansborr workbench;
its public README/architecture offer no newly verified83-card recovery gate.
107 is selection-only, zero experiments/payloads/keys/plaintext, not a new
family exclusion. It prevents another framing-only or seed-only retry.

[Hoang, Morris and Rogaway, swap-or-not](https://arxiv.org/abs/1208.1176v2)
was submitted2012, revised2014; the currently returned PDF's own dateline
says May22,2018. Its generalized-domain Fig3 pairs x with k-x modulo N,
then uses a pair-consistent Boolean function to select a swap. That works
on arbitrary N, including83. Read Fig3/context via the primary PDF; do not
claim a paper-provided Noita cipher or transfer its multiround security.

108 is our ONE-ROUND GAK adaptation with a mandatory head-pair swap. This is
not73's CRC/PM sampled per-letter permutations,38's full-deck reversal, a
common fixed-Q swap/gather variant, or87's stopped unknown-Q propagation.
It is not evidence of developer usage. The rationale is a small-domain,
explicitly reversible pair shuffle with a complete small key, rather than
another unspecified arbitrary action bank. Existing involution plaintext
constraints remain applicable; no claim that this alone fits all Eye data.

## Exact complete keys and framing

Only EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `,
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, EN31=EN27+`.,!?`, FI34=FI30+`.,!?`.
NFC uppercase, exact canonical order, no guessed letter permutation.
Words: LUMIKKI,KOLMISILMÄ,NOITA,SAMPO,KALEVALA,VÄINÄMÖINEN,ILMARINEN,LOUHI.
Base D is stable-unique ord(ch)%83 of word bytes decoded as Unicode letters,
then unused0..82 ascending. Initial D0[i]=base[(i+rho)%83], common acrossnine.
Two independent key parameters: literal word and rho. No unknown D fit.

Plaintext index p selects k=p+1,1..N. Partition positions into unordered
pairs {x,y}, y=(k-x)%83. Fix the unique self-pair. Always swap {0,k}; for
every other nonself pair swap iff
SHA256(word_UTF8 + byte(0) + byte(k) + byte(max(x,y)))[0] & 1.
word_UTF8 is exactly the NFC-uppercase word above. No hex text, terminator,
length prefix, extra round, IV, counter, hash/byte/word variant or reseeding.
Apply all these disjoint swaps, then emit the new head card. Every action
is an involution with T_p(0)=k, hence every next emission differs from the
current head. Read positions1..N are injective, so known-key decoding is
unique: locate c in pre-event deck, require rank1..N, p=rank-1, then apply
that action. The mandatory-head override is ours, not the paper's rule.

c0 metadata discarded, c1 event0,15 header text events carried through c16;
no body reset, c0-dependent key, per-message deck or reversed framing.
For each word/inventory enumerate every possible first plaintext character;
rho=(base.index(c1)-(p+1))%83. Exactly8*(27+30+31+34)=976 nominal COMPLETE
keys. The1680 other nominal word/rho/inventory choices fail the first output
read-set membership, zero decryption-trial credit. Deduplicate exact full
key/inventory aliases if any. Equal ciphertext prefixes are not independent
evidence for the imposed first-character guesses. No source phrase packet
is needed unless a full E1 survives; no extra cribs are selected afterwards.
Only a surviving full E1 proceeds through the other eight messages.

Halt before update at the first invalid read rank; retain its position and
STATE_UNKNOWN, with no skipped symbol or rank repair. Reencrypt each entire
valid prefix independently. Inspect every distinct nonempty produced string,
with multiplicities/origins retained, and every full candidate if any.
Substantive uncribbed English/Finnish plus exact wire replay is SIGNAL;
isolated words or valid ranks alone are not evidence of a solution.

## Controls and input boundaries

Before canonical access: check all83 entries/all letter actions for all
8word/four inventory banks, involution/permutation/head movement/readouts;
compute physical reachable emission slots for each bank, excluding any
bank with fewer than83 reachable cards. Check four public known-key cases
(one/inventory), independent explicit-pair swaps versus permutation gather,
first-character rho derivation, strict invalid ranks, c0 discard and body
carry. Known plaintext fixtures use the recorded allnine lengths/actual
common2 and exact24/20 group prefix geometry, with divergent continuations.
These literal-key implementation controls are not a blind fitted-key gate.
If a control fails, stop before Eye access; do not tune this suite.

Exact read allowlist: AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md,
data/research-map.json, notes/SOURCES.md, notes/DEV_STATEMENTS.md,
notes/SMALL_DECK_PHASE_SUMMARY.md, notes/HEADER_IV_KSA_20261016.md,
notes/PUBLISHED_DECK_RULES_20261016.md,
notes/ARBITRARY_LETTER_BANK_PREFLIGHT_20261016.md,
scripts/isomorphism_deck.py, results/tier2_crc_headers_20261010/DECISION.md,
results/tier1_hash_dictionary_20261010/RESULT.json (metadata only; read before
this selection), own source/receipts, and AFTER controls ONLY
data/derived/messages.json (834847B,
SHA256b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08).
No fixture, broad raw/results/scratch/truth search, run_all.py, downloaded
code execution, new login/download, external post, optimization or completion.
Keep exact source/bulk controls/trials under ignored generated/ with compact
size/hash manifest and fresh-output regeneration commands. One menu only;
stop108 without new words/rounds/pairings/initial books/rank/framing repair.

## Executed outcome

All32 word/inventory action banks reach all83 physical slots. Before Eye
access,81008 permutation/involution entries,29968 pairs verifying38's old
involution/double-letter identity,4108 independent state events,36 full
public-control messages,36 carried bodies and8 invalid-rank checks pass.
The four known-key cases reproduce the allnine lengths, common2 and exact
24/20 group prefixes with divergent continuations. No blind-gate credit.

All976 distinct complete keys fail E1 at c2..c9:864/52/18/28/10/2/2 failures
at c2/3/4/5/6/7/9 respectively. Maximum valid prefix8; longest examples are
`CZIF,P.Y` and `J?FBJQGS`. Every retained prefix was independently reencrypted.
All976 diagnostics/1212 characters were inspected through their90 distinct
strings/230 distinct-string characters, with non-ASCII/whitespace escaped.
Zero full E1, zero other-message trajectories, zero body text and zero
substantive uncribbed text. The remaining1680 nominal rotations fail first
output membership and are not additional executed trials. No source phrase
packet was opened. First-character guesses are hypotheses, not evidence.

Receipts are in results/tier1_swap_or_not_literal_20261016/. Immutable
RESULT retains its pre-inspection AWAITING_READING status; READING finishes
it as NOTHING. MANIFEST pins the exact15696-byte executed source
(SHA256cf024b2c61605e7f11a9aac2ee9e2cc9513c7c342917dcf3eccb02af0453a9f0),
pre-input note snapshot, public controls and full trials. KEY_PAIRS lists
all eight word rows. Its fresh-output commands regenerate the two passes;
then inspect every string before creating the reading/manifests. Python3
standard library only. Bulk data remain ignored; original bytes retained.

This closes those976 complete literal keys only. Arbitrary initial books,
other keys, multiround/pairing constructions and the full GAK family remain
open. Stop108; no new words/rounds/pairings/ranks/framing or unknown-book fit.
No Tier2 promotion, research-map node, independent review, post or download.
