#99 opaque header initializes the body deck

Status: completed Tier1 NOTHING for all210 stated pairs,17:11UTC.
Pre-input specification and release are retained below.
Root owns this note, scripts/tier1_header_iv_ksa.py and
results/tier1_header_iv_ksa_20261016/. Read-only overlap helper owns NONE.
Local stop18:05UTC; global October17 05:46:59UTC remains unchanged.
No fitted unknown cards/actions, source-window search or stopped solver reuse.

Hypothesis: c0 is metadata; c1..c15 are opaque numeric IV bytes, not plaintext.
Initialize identity D=0..82 separately for each message using exactly83 RC4
KSA swaps: j=0; for i=0..82, j=(j+D[i]+IV[i mod15]) mod83, swap D[i]/D[j].
No keyword, PRGA, drop, UTF-8 conversion or other header/seed selection.
This is an invented adaptation, with no verified Noita-source attribution.

Body starts c16. Plaintext is one exact ordered inventory:
EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `;
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `;
EN31=EN27 followed by `.,!?`, FI34=FI30 followed by `.,!?`.
One global offset v=1..83-N gives r=v+index(character), never rank0.
Emit D[r], swap0/r, then gather Q=[0,1,42,2,43,...,41,82]. This is the old
reserved-head82-tail out-faro, not the odd83-card faro. Body repeats adjacent
are impossible because the emitted card remains at0; header/body-boundary
nonrepeat is not guaranteed. Positional body actions give conditional fixed
label-substitution isomorphs between different initial decks for equal action
histories. This does not assert that every observed Eye isomorph is explained.

Known IV fixes the full starting deck. A first-body crib character fixes
v=position_D(c16)-index(character). Exhaust all210 inventory/offset pairs;
discard invalid ranks without repair or skipping. Only candidates that read
all of E1 proceed to every remaining body, using the SAME inventory/offset.
Re-encrypt every retained prefix and every complete body, preserving exact
stop/rank. A readable all-body continuation would be SIGNAL; short fragments
are not. A negative stops this exact construction; no IV-length, Q, word,
alphabet ordering, offset wrap or framing expansion after the result.

## Inputs and controls

First, a declared framing-fact read only: data/derived/messages.json,
834847B/SHA256 b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Record lengths, c0,15-symbol headers and longest common prefixes, without
running an Eye decoder. Allnine are exposed, no heldout/blinding claim.
This also checks a documentation problem:96's synthetic common15 prefix
was imposed on allnine, although only the two24/20 groups are established.
That control geometry must not be described as matching the actual corpus.
96's actual E1-only source contradictions do not depend on a common15 prefix.
Preserve its executed sources/receipts; correct interpretation alongside them.

Before actual decryption: four public known-key controls EN27/FI30/EN31/FI34,
seeds99300..99303, offsets1/12/32/47. Use actual header equality geometry,
globally relabeled IV cards, actual body lengths, group body starts9/5 and
separate literal continuation texts. Each body has a declared alphabet-
coverage suffix; these are implementation texts, not proposed Eye plaintext.
Require exact full roundtrip of allnine bodies, independent KSA/update oracle
agreement, and unique true-offset recovery within the true inventory in4/4.
Other-inventory ambiguities are reported, not silently counted as key failures.
Header/body boundary repeats are reported, never suppressed by choosing seeds.
No blind fitted-key gate credit. No retry seeds or adapted thresholds.

Check KSA mechanics at256 with the public RFC6229 key0102030405 first32
keystream bytes (https://www.rfc-editor.org/rfc/rfc6229.txt); PRGA exists only
in this reference test, never in99's body decoder. Check all82 body rank
updates using an independent original-position-to-new-position oracle and
state-by-state control replay. Only after PASS run the actual210-pair screen.

Supplemental exact allowlist: instructions/IDEAS/map, README, notes/
HOMOPHONIC_KALEVALA_SCREEN.md, HOMOPHONIC_FIXED_POLYGRAM_SCREEN.md,
HOMOPHONES.md, COMPACT_RING_THREE_CRIBS_20261016.md,
HEADER_BOOTSTRAP_DECK_PLAN_20261013.md, HEADER_MTF_ROTATE_PLAN_20261015.md,
ODD_FARO_PREFLIGHT_20261016.md; scripts/tier1_rc4_hold_deck.py as text only;
own new public controls, sources and receipts. No other raw/results/scratch/
truth/private fixture, broad scan, run_all, download/login or external post.
No Tier2 freeze/review/map entry. Preserve exact executed source and ignored
public control packet, compact SHA/size manifest and reproduction commands.

Candidate98 was cancelled before input/implementation: the proposed general
stationary homophonic whole-Kalevala screen is an exact subset of the October4
76,695,872 comparisons/128 cases/0 full matches. No new batch or finding.

## Geometry and control outcome; actual release17:11UTC

The pinned geometry read finds an allnine common c1 prefix of TWO symbols.
Exactly five different15-symbol headers exist: G1, G2, E3, W3 and W2.
Four new controls preserve those header equalities, actual body lengths and
the two9/5 shared body starts; they do not impose a common15-symbol prefix.

All four controls recover their true offset uniquely within the true
inventory; all3568 known-key body events decode/reencrypt and agree with the
independent position oracle. All82 rank updates agree; the256-state RC4
reference matches32 RFC6229 bytes. No control has a header/body boundary
repeat, although the construction does not guarantee this in general.
Other inventories leave4/8/5/1 globally valid pairs respectively: full rank
validity alone does not establish which alphabet or plaintext is correct.
This is public deterministic finite-key validation,0 blind fitted-key credit.

Source14389B/SHA256
8e22cf6d5bce4131a0e445100c541238c15c8bbb76befa488a315b6eaf5591fd
is retained byte-for-byte in generated/EXECUTED_SOURCE.py. Before any actual
decoding, release the predeclared210 pairs against the single pinned canonical
file. No source corpus/crib packet, keyword, missing permutation or null is
introduced. Full E1 candidates alone proceed to the remaining eight bodies.

## Actual outcome

| Inventory | Offsets | Full E1 bodies | Longest valid prefix |
| --- | ---: | ---: | ---: |
| EN27 |56|0|1|
| FI30 |53|0|1|
| EN31 |52|0|1|
| FI34 |49|0|1|

Every pair fails at c16 or c17, before any complete E1 body or other-message
decoding. All210 diagnostic prefixes were read:182 empty and28 single
characters, no words/continuations. Exact retained-prefix re-encryption passes.
No initial cards were fitted, no complete message/key/plaintext recovered.
This rejects the specified IV/KSA/faro/offset composition, not public-header
initialization generally, ordinary RC4, other GAK actions or unknown decks.
Stop this composition without repairing its IV/seed/Q/rank/frame choices.

Reproduction and SHA/size pins: results/tier1_header_iv_ksa_20261016/
MANIFEST.json. PUBLIC_CONTROLS.json.gz is5744B; ACTUAL_READINGS.json.gz is872B;
both and the exact14389B executed script stay ignored under generated/.
GEOMETRY/CONTROL/RESULT/MANIFEST are compact committed receipts. Geometry is
a re-used ciphertext fact, not a new community discovery or fresh holdout.
