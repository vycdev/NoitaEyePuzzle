# Tail rotation and top swap: public model preparation - October 17, 2026

Status: public mathematical/model controls PASS, completed at 11:46 UTC.
No fitted-key campaign,
fresh suite, actual Eye input or null run is authorized by this note. The
original gate remains in force; the user declined the replacement.
Do not restart affine/prefix workers or extend their budgets.

## Model and overlap

This is ranked candidate two in TRACK_B_PREFIX_SELECTION_20261017.md. There
is one common arbitrary initial deck of 83 distinct labelled cards. For a
plaintext action j, rotate positions 1..82 left by k_j modulo 82, swap
positions 0 and 1, then emit the new top. Use at most K distinct offsets,
K=27/30 for the declared English/Finnish inventory capacities. Actual human
letter names are not supplied by anonymous action classes. Offset zero is
valid. Every offset replaces the held top with a different card, so adjacent
outputs cannot repeat.

Prospective framing remains c0 external metadata, c1 first action, all 15
header positions processed, forward, one common deck reset for each message.
No actual packet or alternative framing is accessed in this preparation.

Root and the read-only selection helper checked IDEAS and research-map plus
CYCLE82, DECK_ORBIT, GENERAL_ORBITS, ARBITRARY_CUT_DECK_PLAN_20261012,
ROTATE_CUT_DECK_PLAN_20261012 and the prefix-selection note. The old fixed
82-cycle base is shared by every letter; this model's rotation varies with
the current action. The earlier literal previous-rank rotation uses the old
previous letter and fixed keyword decks. Neither is this joint free-bank,
free-deck model. No existing negative is transferred, no actual test repeated.

## Fixed-site reduction

For a candidate initial held label H, name each immutable ring site by the
card initially occupying it. The other 82 labels have unknown bijective
coordinates X_s in Z82. The initial ring head is coordinate zero; its label
is not fixed. Maintain which card occupies each site and which card is held.

For every output c, reject if c is currently held. Its current site s is
determined by the observed cards and H, independently of X. The forced offset is

    k_event = X_s - previous_head (mod82).

Then write the old held card into site s, hold c, and set head=X_s. Initially
head=0, so the first forced offset is X_(first output). Reset all contents,
held card and head for every message, retaining X and the shared offset bank.
At most K distinct forced offsets across all messages is necessary and
sufficient: assigning each site's card to its coordinate constructs the full
initial deck, and the forced offsets replay every physical action exactly.

This replaces dynamic deck-position variables with one coordinate permutation
and an offset palette. It does not make permutation/palette recovery easy or
establish uniqueness. Do not fix one site at coordinate zero as a translation
gauge: the initial head is already zero, and translation would change the
first action. Multiplying all coordinates and offsets by a unit modulo 82 is
a true read-position-preserving conjugacy. There are 40 such units.

Static consequences to test on public examples only:

- Every internal output pattern A,B,A corresponds exactly to offset zero at
  its last event. The first two positions do not supply an internal triple.
- With d=gcd(82, all offsets), exactly 1+82/d card labels are reachable over
  all words: the held card and the subgroup of accessible ring sites. Full
  83-card reachability requires d=1. This is a capacity law, not an Eye result.
- The reset ambiguity extends through two actions. Let M_k be the full action.
  Given a common post-second deck D2, every ordered offset pair (u,v) gives
  D0'=inverse(M_u) inverse(M_v) D2 with the same first two outputs. Every M_v
  sends old held position zero to the same tail anchor, preserving the first
  emitted label on inversion. Distinct offsets give K squared distinct raw
  initial decks. A future gate must retain this ambiguity, not grade a single
  original reset. This is not ordinary all-word encoder equivalence.

## Bounded public checks and ownership

No 83-card fitted recovery is run. Prepare an independently materialized
encoder, fixed-site extractor, and tiny exhaustive coordinate/deck oracles.
Compare complete forced-offset maps for all candidate initial decks, not
merely one feasibility verdict. Cover short single messages, joint common
reset messages, zero offsets and forbidden adjacent repeats. On public known
83-card examples, check the forced offsets, full replay, 40 unit conjugacies
and all K squared two-step reset alternatives. No private or hidden key exists
for these checks; they earn zero fresh-gate credit or actual-input evidence.

Root owns this note, eventual scripts/tail_slot_model_public.py, its compact
results/tail_slot_model_20261017/ receipts and the ledger. A temporary helper
may own only tail_slot_development.py in the existing isolated worktree
C:/Users/Vycto/.codex/worktrees/affine-deck-track-a/NoitaEyePuzzle.
Its exact read allowlist is this note, AGENTS.md and no other project input.
The helper must not inspect old worktree packets/dependencies/outputs, private
answers, raw data or the fixture. It returns source without running it; root
integrates explicitly before any public execution and removes the temporary
file. No concurrent implementation writes the main checkout.

This is Tier 1 preparation: no new research-map node, freeze, independent
review or puzzle SIGNAL claim. One ordinary integration review suffices.
Any actual or fresh fitted campaign still needs the authorized gate, exact
framing, source/budget freeze, withheld predictions and matched nulls.

## Observed public result and retained scope

Source from the temporary helper was integrated byte-for-byte: 13,614 bytes,
SHA-256 a8b8f9eca283aee19bed709f6e8c1eabfc371ae3296fabf01f6ee752b00f6a24.
Root read the complete source, committed it at 6743dcd, and ran it once:

    python scripts/tail_slot_model_public.py --output results/tail_slot_model_20261017/CONTROL.json

All 426 tiny packet checks agree on their complete 7,740 initial-deck entries
and 1,140 capacity-threshold verdicts. The checks include joint resets and
forbidden adjacent repeats. There are 7,860 tiny internal-triple checks.
The known 83-card/27-action and 83-card/30-action examples each have 1,027
events, use all labels/actions, recover the given-key forced offsets exactly,
and replay physically. Both pass all 40 unit conjugacies. Their two-step
reset sets contain 729 and 900 distinct raw initial decks respectively.
The independent physical position-orbit search matches the gcd support law
for 245 small banks, with 4,109 action-triple checks.

These counts validate the representation on public examples; no unknown key
was recovered. The script has no fitted recovery worker. The original-key
gate cannot be replaced by post-second-state recovery or the reset list.
No fresh suite, actual/null run, readable text, family exclusion or gate credit
follows. The compact [receipt](../results/tail_slot_model_20261017/CONTROL.json)
pins the executed source. The owned temporary source was removed after exact
integration; all existing affine worktree files remain untouched.

Static further reduction, conditional on common first two outputs A,B: the
post-second deck necessarily has B at position0 and A at position1. Its tail
sites can therefore be named by the labels except B, with X[A]=0, held B
and head0. Process suffix events from the third action onward. Every such
state/bank fit extends back through all ordered bank action pairs as above.
This is an exact encoder reparameterization under that stated condition,
not permission to change the key-recovery target. Missing bank entries or
actions used only in the first two positions remain unsupported. No fitted
worker has used the reduction or opened actual input. The read-only
action_identifiability_candidate helper derived it from the named notes,
with no implementation, experiment or additional result review.
