# Josephus count-out deck63

Status: completed October16,2026; NOTHING for the stated complete-key family.
The pre-computation plan below is retained. Root owns this note,
scripts/tier1_josephus_deck_cribs.py and results/tier1_josephus_deck_20261016/.
Read-only selector owns no paths; no concurrent implementation. Local deadline
12:00UTC, actual cap300s; overall October17 05:46:59UTC remains unchanged.

Hypothesis: each plaintext character chooses a Josephus count-out rebuild of
an83-card deck. This is an invented adaptation of a classical counting
operation, with no developer/authorship claim. The exact ledger/map and phase
summary overlap check found no count-out/Josephus trial. It differs from a
fixed common Q, per-letter pull3 powers, packet reversal or endpoint insertion.
No direction/resumption/initial-book/menu expansion follows a negative result.

## Complete rule and finite key space

Exact plaintext memberships/orders: EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `,
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, EN31=`ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?`,
FI34=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?`. Uppercase literal text, no repairs.
83 is deck size, not plaintext size. c0 is metadata, c1 is first plaintext,
header15 carries into body, one common key/reset across allnine exposed texts.

Let N be inventory size, v=1..83-N, rho=0..82. Initial D[i]=(i+rho)%83.
For plaintext index p=0..N-1 read j=p+v; emit D[j]. Build J_j by starting at
original position0, counting j+1 cards among remaining cards (current counts
as1), removing that position and resuming at its successor, until all83
positions are listed. Gather D_new[i]=D[J_j[i]]. Use this exact forward count
convention only. J_j[0]=j, so emitted card becomes new head0; next j>0 forbids
adjacent repeated outputs. Actions are positional; common states/plaintext
have conditional output relabeling isomorphs. This does not establish that all
observed isomorphs, flatness or mod101 follow from the model.

The first known character p0 and c1=66 give the COMPLETE remaining rotation:
rho=(66-p0-v)%83. Enumerate all allowed v and every possible first character,
not an inferred/tailored alphabet. This covers1512/1590/1612/1666 complete keys
for the four memberships,6380 total. No arbitrary cut/action table, unknown
initial permutation, optimization, RNG/keyword seed or partial completion.
The ciphertext forces subsequent read ranks for a known rho independently of
v/N, so identical numeric trajectories may be cached without changing the menu.

## Controls before actual access

Four new public given-key controls, seeds63300..63303, each small inventory and
firstfour unchanged54 tablet source models. Random allowed v/rho; encode the
source98 followed by each inventory twice and137 seeded random characters.
Check two independent count-out constructions (deque rotation versus literal
one-at-a-time counting), every J_j permutation/first card/inverse update,
full plaintext/state recovery, no adjacent repeats, carried-header replay and
the first-character-derived key. Enumerate the allowed v to recover the
planted key from its98-character crib; require one exact key in each control.
These are public given-key/direct-derivation controls,0 blind fitted-key gate
credit. No solver calibration is reopened.

## Actual/readable output

After controls pass, enumerate all6380 complete crib-first-character keys.
Reject at the first forced read rank outside v..v+N-1. E1 is checked first;
only survivors run the other eight texts and compare full98 tablet guesses.
Check every shared-opening member under the same key. Every fully valid key
decrypts allnine without UNKNOWN assignments and must exactly reencrypt.
Read all distinct valid-prefix diagnostics, preserving their known invalid
terminal position; no language/reading credit for unsupported suffixes. Read
all fully valid continuations. Substantive uncribbed FI/EN is SIGNAL and must
be reported immediately/promoted; isolated words are not a solve. No p-value
or language score is needed. No full plaintext/reencryption credit for keys
that fail before a message ends.

## Exact input allowlist

Instructions, notes/IDEAS.md, data/research-map.json,
notes/SMALL_DECK_PHASE_SUMMARY.md and this note. No old result/source scans.

- results/tier1_tablet_affine_20261016/generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86;
  current-English source54 controls/candidate comparisons, not authenticated
  October plaintext. No source expansion.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
  ONLY after fresh controls pass. Allnine already exposed, no holdout claim.

Tier1 only: no freeze/reviewer/map entry. No private fixture, scratch/truth,
broad raw/results search, run_all, downloads/logins/posts, new thread or stopped
fitter. Compact receipts committed; larger key table ignored under generated/,
with hash/size and exact regeneration command. Standard ledger/build/budget
checks and commit/push checkpoint follow.

## Outcome - October16,2026

Before actual access, both count-out constructions agreed on all82 permutations;
inverse checks passed. Four public controls recovered their unique exact crib
key, full1184 characters and191/197/199/205 uncribbed characters. These earn0
blind fitted-key gate credit and do not reopen a stopped fitter.

The one actual batch at11:14:34UTC took0.125s. All6380 complete keys fail E1
byc10;0 full E1/allnine keys,0 tablet comparisons and no other-message trial.
The82 cached E1 numeric trajectories cover8036 events, not extra keys. All988
distinct known-invalid prefix diagnostics/2746 characters were read, longest9;
non-ASCII strings were reread with exact Unicode escapes after the console
rendering substituted glyphs. Isolated words such as SEA/WED are not coherent
passages and every associated key has a known invalid next rank. No SIGNAL.

Scope: ordered D0 rotations, these four inventories/contiguous q+v actions,
this exact Josephus convention and c0metadata/common-reset/header-carry frame.
Arbitrary initial decks, arbitrary letter cuts, other count conventions or
framing remain open. No general Josephus/GAK exclusion is claimed. Do not
extend this rule's key/initializer/menu in response to the failure.

[Receipts/scope/reproduction](../results/tier1_josephus_deck_20261016/INTERPRETATION.md).
