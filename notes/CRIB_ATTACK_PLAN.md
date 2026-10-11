# Alphabet-first crib preflight, October 11, 2026

Read-only model/input preflight; zero decryptions, key derivations, solver runs,
new cipher/key pairs or 82-character adaptations. A fixed, independently ordered
83-character plaintext inventory is still required from root. This document
does not select one. All nine ciphertext messages were previously exposed.

## Verified opening geometry

Positions below are zero-based canonical numerical-label indices c0,c1,...,
not physical glyph cells. Each label is the unchanged literal integer0..82.

| Group | Literal prefix from c0 | Shared run from c1 | Shared body from c16 | Pairwise agreement |
|---|---:|---:|---:|---|
| E1/W1/E2 | 0 | 24: c1..c24 | 9: c16..c24 | Every pair has exactly these lengths |
| E4/W4/E5 | 0 | 20: c1..c20 | 5: c16..c20 | Every pair has exactly these lengths |

The first labels are E1=50,W1=80,E2=36,E4=27,W4=77,E5=33. The shared runs
stop because their next labels differ. All nine share c1,c2=[66,5]. W2/W3 share
five labels from c1; E3 shares nine from c1 with each of E4/W4/E5. Exact values,
all36 pairwise c1-prefix lengths and input pins are in the preflight receipt.

There is no literal common full-stream prefix including c0. A phrase of about20
characters cannot be described as a common body-only opening: the verified
body overlaps are only9 and5. Do not silently bridge or erase header positions.

The named existing models have different meanings for c0:

- Original cyclic keyword autokey decodes c0 from a virtual primer and advances
  to R(c0). Its first two plaintext slots can differ between these messages;
  equal fixed-coordinate increments start at c2. The columnar-step variant uses
  c0 as observed previous-state metadata and likewise has a message-specific
  first event c1. Under the same fixed R/palette/phase, shared increments are
  c2..c24 (23) and c2..c20 (19), not24 and20.
- The named XGAK and unequal-Chaocipher scripts decode and update on c0. Their
  differing c0 values can produce different decks/books before c1. Equal later
  ciphertext labels do not by themselves identify equal plaintext or state.
- A future ordinary substitution/Vigenere/Hill attempt may instead declare c0
  metadata ignored by its internal substitution, reset at c1, and phase0 there.
  This is a new explicit framing assumption, not inherited from those models.
  If c1..c15 are plaintext, body c16 carries clock15. If all16 header labels are
  nonce/nontext instead, the above24/20 symbols cannot be used as opening-text
  evidence; that protocol needs a different, explicitly justified plan.

## Ranked small-parameter attacks, conditional on fixed83

For these proposals P is root's future fixed83 inventory/order and p=P.index(x).
The ciphertext coordinate is explicitly the canonical label integer c, not a
freely fitted permutation. Fix one full-forward framing: c0 ignored metadata,
c1 first text event t0; no body reset, header text c1..c15 carries into body.
No implementation or actual crib/key computation is authorized by this note.

| Rank | Attack and analytical identification | What20 symbols identify | Unconstrained parameters / limits |
|---|---|---|---|
| 1 | Ordinary Vigenere modulo83, y_t=(p_t+k[t mod L]) mod83, y_t=c_(t+1). Predeclare L=1..10; residuals h_t=(y_t-p_t) mod83 must repeat with L across the entire crib. Deduplicate keys with the same minimal period. | The complete L-residue key, with at least two cycles for a20-symbol crib; all remaining text is then mechanically decodable. No free substitution entries. | This fixes canonical ciphertext coordinates and exact phase. If no period fits, that crib/model fails. Shared ciphertext yields the same derived key tautologically. It permits adjacent ciphertext repeats and does not explain their global absence. |
| 2 | Plaintext-autokey modulo83, y_t=p_t+k_t, k_t=primer[t] for t<L and p_(t-L) afterward. Predeclare L=1..10. Derive the L primer residues from the crib prefix; check y_t-p_t=p_(t-L) on every remaining crib slot. | A complete primer for each eligible L and a deterministic decoder beyond the crib, not a search over arbitrary feedback tables. | Exact lag/reset/frame must be logged. This revisits an existing plaintext-feedback family through fixed83 analytical crib derivation, not the old literal-word82 rules or stopped unknown-table recovery. It too permits repeats; no structural no-repeat claim. |
| 3, optional | Affine Hill digraphs over F83: y=M p+b on paired events starting c1. Use the first lexicographically earliest three affine-independent plaintext pairs; solve their3x3 coordinate system for the six residues of M,b. Require det(M)!=0 and verify every remaining complete crib pair. | The full2x2 matrix and2-vector from about20 symbols (10 pairs), if an independent basis exists. No unknown alphabet permutation. | This is a different key-identification task from the earlier supplied-key shear-pair trials, but not a new family novelty claim. A non-independent crib cannot identify the key. Pair phase and final singleton rule need explicit root approval; do not pad/drop or pretend a prefix-only check validates the last slot. |

Rank1 is the cheapest first execution proposal once root supplies a survivor:
fixed P identifier/order, canonical cipher coordinates, c0 ignored metadata,
c1 phase0, periods1..10 and the exact crib list below. Derive keys, do not score
or optimize them; record CRIB HIT compatibility separately from readable
uncribbed text. A key derived in E1 applies unchanged to W1/E2 only under those
framing assumptions. Repeating the derivation against their identical opening
is not independent confirmation. Apply each candidate to all nine, retaining
every position, and read beyond the crib before considering promotion.

All three proposals are conditional classic83 models. They deliberately do not
replace a symbol by an82-rank gap, add a no-repeat layer, fit cipher coordinates,
select a new alphabet per cipher, or claim a complete explanation of the known
structure. If a future admissibility rule requires universal no-repeat output,
these ordinary bijective83 models do not establish that property and should
not be presented as structural survivors.

## Why the named nonlinear models do not yet offer this attack

Fixing P83 alone does not fix the83-label ciphertext permutation R. An
unrestricted additive conjugacy can leave at least63 initial label coordinates
unseen by a20-label crib; repeated openings add no new edges. A partially
identified coordinate graph is not a complete key or a decoder for unseen
labels. Use a predeclared small coordinate family (such as identity), or stop
with an identification gap. Do not reopen the calibrated-failed wholeword/
unknown-coordinate solvers named by the historical map.

The supplied-key XGAK has83 derived transition tables, each rearranging82
nonhold positions. Treating those as free gives6,806 permutation entries plus
an initial deck. A20-symbol crib does not identify them. The SHA256 expansion
has no proposed analytical inverse to a keyword; candidate-word filtering
would be a different supplied-key search, not crib-derived general recovery.

The named Chaocipher has unknown left/right initial books and position-dependent
updates. The crib reveals character/card correspondences along an unknown
position trajectory, leaving most initial entries unconstrained. No compact
complete-state derivation is presently specified. The old83/82 source may only
inform this limitation; do not implement an83/83 update by guessing midpoint,
reserved rank, duplicate book or handling of equal output.

## Draft literal opening cribs

Every phrase below is **GENERATED GUESS**, not a sourced Noita quote, a recovered
answer or a claim that the author used the phrase. Lore/name associations are
only familiar names visible in the allowlisted ledger. No new lore/key/answer
packet was read. Finnish wording is a hypothesis, not a linguistic oracle.

Normalization is exactly NFC, Unicode uppercase, NFC again, then collapse
whitespace to one U+0020 and strip outer whitespace. Preserve accents and
punctuation; do not remove unsupported symbols, truncate or pad. Length counts
Unicode characters including internal spaces/punctuation. Membership in root's
P83 must be checked before any future trial; unsupported cribs are ineligible.

| ID | Language/type | Exact normalized crib | Length | Provenance |
|---|---|---|---:|---|
| G01 | FI greeting | TERVETULOA MATKAAJA | 19 | GENERATED GUESS |
| G02 | FI greeting | HYVÄÄ PÄIVÄÄ, ETSIJÄ | 20 | GENERATED GUESS |
| G03 | FI title/lore | NOIDAN SALAINEN VIESTI | 22 | GENERATED GUESS |
| G04 | FI title/lore | KOLMISILMÄN SALAISUUS | 21 | GENERATED GUESS |
| G05 | EN greeting | WELCOME TO THE WORLD | 20 | GENERATED GUESS |
| G06 | EN greeting | GREETINGS, TRAVELLER | 20 | GENERATED GUESS |
| G07 | EN opening | A MESSAGE FOR YOU | 17 | GENERATED GUESS |
| G08 | EN title/lore | THE SONG OF KALEVALA | 20 | GENERATED GUESS |

G03/G04 exceed the20-label shared run of E4/W4/E5; do not trim them to manufacture
shared-opening support. Under the c0-as-previous gap/autokey framing, that
group has only19 shared transitions, so even a20-character phrase would exceed
its common segment. No phrase was applied to actual ciphertext in this task.

## Promotion and record

Record the complete tuple: cipher/adaptation, fixed83 alphabet ID/order,
cipher-coordinate assumption, crib ID/literal/length, start index, period/lag
or matrix, actual derived key, c0/header/body treatment. A successful derivation
is **CRIB HIT**, never independently confirmed text just because the same
ciphertext segment accepts the same imposed crib. Require sustained coherent
uncribbed Finnish/English under the unchanged key, ordinary from-text
reencryption with all framing/state accounted for, then notify root for Tier2.

This preflight used only current root instructions/ledger/map, the canonical
public message packet and the four exact named source files if present. All
four existed and were parsed/read only; no historical module was imported or
executed. No outputs, private fixture, truth, key packet, new source, solver,
null, reviewer, map edits, root edits or Git operations. Owned artifacts only:
this note and results/crib_preflight_20261011/RESULT.json in the geometry worktree.
