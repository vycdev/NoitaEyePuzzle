#109 dedicated fixed SPACE-slot prediction

Status: completed Tier1 NOTHING for the declared source/family, October16
18:42UTC. Pre-input rule retained below; executed outcome follows at the end.
Root owns this note, scripts/tier1_fixed_space_register.py and
results/tier1_fixed_space_register_20261016/. Read-only helper owns NONE.
Local stop19:45UTC, overall October17 05:46:59UTC unchanged.

## Why this question and its exact scope

The complete-key preflight found no new identifiable authored rotor rule.
Clockwise/bidirectional Wadsworth and the c0 head-swap occurrence test are
already covered or unspecified;46 already tested the latter. No new seed,
initial-book guess, literal-word menu or stopped recovery run is launched.
Instead test a key-free necessary plaintext prediction of an ENTIRE family.
This is not108's unknown-book extension or104's selected faro propagation.

Consider any83-card cipher: character p selects a distinct nonhead read rank
r_p, emits D[r_p], swaps0/r_p, then gathers any permutation Q fixing0.
Assume SPACE's rank r_SPACE is ALSO fixed by Q. All ranks/initial cards/Q
are otherwise arbitrary; N may be EN27/FI30 or declared punctuation variants.
The theorem even allows Q_t to vary if every Q_t fixes0 and r_SPACE.
No fixed numeric SPACE rank, dense palette, keyword or faro is assumed.
Equivalently, non-SPACE events never touch the stored SPACE card; a SPACE
event exchanges that card with the previous emitted card/current head.

After SPACE at event s>0, its stored card is c[s-1]. The next SPACE is at
the FIRST later occurrence of that card: it cannot be emitted by another
character while stored in that slot. If no later occurrence exists, no
later SPACE is possible. The first SPACE emits an initial card not emitted
earlier. These absence/terminal conditions strengthen the informal initial
equality-only relaxation BEFORE computation; no weak DP scan was executed.

Enumerate all83*82=6806 distinct ordered (initial SPACE card F, initial head H)
pairs. For each observed text stream, scan in order: c[t]==stored F FORCES
SPACE and replaces F by the preceding emitted head; otherwise it FORCES
non-SPACE. Update the head to c[t] every event. This includes leading SPACE,
unknown initial head, repeated SPACE and terminal conditions exactly. Collapse
identical masks, retaining pair aliases. These are two-card partial states,
NOT full deck keys/decoders; a surviving mask is necessary compatibility only.
The common-reset hypothesis uses the same F/H across allnine messages; this
screen may reject it from E1 alone. No claim of complete GAK sufficiency.

c0 discarded metadata, c1 first plaintext event, c1..15 header text carried
through body c16. No body reset, c0 seed, suffix-only text or framing choice.
Allnine are exposed, no held-out message or inferred plaintext isomorphs.

## Fixed source test

Use only the already used public Finnish Kalevala PG7000 file, unchanged
NFC-uppercase FI29+SPACE normalization: replace every other character by
SPACE, collapse whitespace and strip the entire corpus once. No per-window
trimming, spelling repair, new edition, dictionary or source expansion.
The retained S corpus is539802 characters; every539705 contiguous98-character
window is an E1 plaintext hypothesis. Compare its EXACT SPACE bitmask with
the complete enumerated E1 mask set. Keep all compatible offsets, or report
zero. No plaintext score, p-value or optimizer: this is a deterministic
necessary-condition source check, not a statistical structure screen.

The historical L version has no SPACE anywhere. Under a common starting deck
and unused dedicated fixed SPACE slot across allnine, its initial card can
never emit. The known all83-label union rules out that allnine hypothesis;
this is the old unused-fixed-slot capacity principle, zero new L trials.
A space-free E1 ALONE or different initial decks is not ruled out by it.

Before source or Eye access, verify four public known83-card examples (all
four canonical small inventories), independent gather/scatter encryption,
literal register replay, leading/double/trailing SPACE, and forced absence
conditions. Exhaust tiny4-card encoders/all short3-letter texts, and compare
the mask enumerator against exhaustive binary masks for tiny no-repeat streams.
No blind fitted-key gate credit: no keys or unassigned actions are recovered.
Any failed control stops before actual/source access, no tuning of this suite.

## Inputs and preservation

Read allowlist: AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md,
data/research-map.json, notes/SOURCES.md, notes/DEV_STATEMENTS.md,
notes/SMALL_DECK_PHASE_SUMMARY.md, notes/UNCLEAR_TRIAGE.md, notes/CYCLE82.md,
notes/SPARSE_FARO_LITERAL_20261016.md,
scripts/tier1_full_kalevala_additive.py (TEXT only, normalization comparison),
own source/receipts, and AFTER controls only:
data/derived/messages.json (834847B,
SHA256b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08);
data/reference_texts/kalevala_finnish_pg7000.txt (658382B,
SHA25623e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631).
No private fixture, broad raw/results/scratch/truth searches, run_all.py,
old result payloads, downloads, external posts, key completion or optimizer.
Exact source, pre-input note, controls and masks/matches go in ignored
generated/, with a committed size/hash manifest and fresh-output commands.
Stop after this family/source/framing check; no alternative fixed letter,
source, slot rule, initialization or partial-key fitting extension.

## Executed outcome and practical consequence

Controls passed before source/Eye access:392 public83-card state comparisons
over four inventories,34992 exhaustive tiny encodings,48 no-repeat streams
and9216 exhaustive binary-mask checks. Four wrong masks reject. No key
recovery, optimizer gate or statistical significance claim.

The6806 possible initial (SPACE card,head) pairs collapse to112 E1 masks.
Their SPACE-count histogram is0:1,1:30,2:42,3:23,4:13,5:3; thus ANY plaintext
in this entire register family contains at most FIVE spaces in its98 text
units. All539705 unchanged PG7000 S98 windows have at least SEVEN spaces,
and none of their exact masks matches. The complete source scan took0.33s;
256 fixed arithmetic mask checkpoints pass. No candidate key, source match,
decryption or decoded character exists. The allnine no-SPACE/L hypothesis
also has the previously stated unused-fixed-slot capacity contradiction;
zero new L-window trials, and no space-free-E1-alone exclusion.

After the result, a separate direct Python str.count check over EVERY source
slice independently reproduces the entire SPACE-count histogram (without
the rolling bit-mask code). It confirms the simple5-versus7 certificate;
this is post-result verification, not a new blind control or tuned result.

This rejects ANY initial deck/other read ranks/arbitrary Q_t fixing0 and
SPACE under this source/framing hypothesis. It does not reject other sources,
unspaced alphabets with no SPACE selector, a moving SPACE slot, other action
families, different framing or GAK generally. For a normally spaced PG7000
candidate, SPACE cannot occupy a nonhead fixed point of the common tail
shuffle. This is a criterion for future model selection, not an invitation
to try another selected shuffle or fit a missing deck. Stop109 unchanged.

Receipts: results/tier1_fixed_space_register_20261016/CONTROL.json,
ACTUAL_STARTED.json, RESULT.json and VERIFICATION.json. MANIFEST pins the
exact12571-byte executed source
(SHA2567783cac02e017bdc125032415bb9ba9bf6db8c50e0faeae7045f37b58134b5dd),
ignored pre-input note, public controls and all masks/aliases/matches.
SUPPLEMENT pins the direct-count verification. Python3 standard library;
MANIFEST gives three fresh-output regeneration commands. No decoded-text
reading packet is needed because no decoder or compatible window exists.
No research-map entry, independent review, new download, login or post.
