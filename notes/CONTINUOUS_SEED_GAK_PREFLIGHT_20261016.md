#70 one continuous lumikki stream keys both initial deck and common shuffle

Status: completed October16,2026; NOTHING for the single declared literal recipe.
Pre-computation plan retained; outcome follows at the end.
Root owns this note, scripts/tier1_continuous_seed_gak.py and
results/tier1_continuous_seed_gak_20261016/. No concurrent implementation.
Local deadline13:20UTC, actual cap60s; overall October17 05:46:59UTC unchanged.
Tier1 exact literal key/forced-cut propagation, no unknown-Q/deck fitting,
new seed menu, independent review/freeze/map entry or stopped solver restart.

## Hypothesis and exact one-key expansion

Use only ASCII bytes b'lumikki' (no case variants). The public lumikki CRC
observation is credited to mvelzel, not a local discovery or proof of a key.
CRC-32/BZIP2 -> state=1+crc mod2147483646, retained guessed seed convention.
Advance Park-Miller state=16807*state mod2147483647 BEFORE every draw, including
size1; binary64 draw=-int(float(size)*(float(state)*-4.656612875e-10)).
Removal-sample0..82 into D0 (83 draws); continue SAME state, without reseeding,
removal-sample1..82 into T (82 more draws); Q=[0]+T. Exactly165 RNG advances.

For a stationary injective plaintext letter/cut table j_p in1..82: emit D[j_p],
swap0,j_p, then gather D_new[i]=swapped[Q[i]]. Q(0)=0 holds the emitted card,
so ordinary letters cannot cause adjacent identical outputs. EN27/FI30/EN31/
FI34 exact memberships/order remain fixed, but order does NOT prescribe cuts.
Same seed/deck/Q/action table/reset across allnine; c0metadata/c1text/header15carry.
Missing letter meanings stay UNKNOWN; one supplied seed fixes D0/Q, not the
unknown cut table. No full key claim from a partial map or numerical cut replay.

This is a guessed minimal continuous expansion, not authenticated Eye/RNG code.
Joint word keying itself is old: October11 shared-swap used numeric-mixed D
and columnar Q;29 keyed D0 with inverse-J Q;39 keyed Q with identity D0.
Continuous XGAK uses separate read-position transition rows, not one common Q.
The exact continuous two-permutation expansion here is not recorded in the
ledger/map. No old failure transfers without matching the full tuple.

## Before target access

Validate retained bitwise CRC against the independent table CRC, including
123456789. Cross-check the165 draws against retained positive-floor/removal
oracle, and first83 cards against37's retained seeded_book. Check full D0/Q
permutations, Q(0)=0, same-word39's Q differs, no reseed/size1 skip.
Use four public arbitrary complete D/Q controls, seeds70300..70303 and four
small inventories: encode known alphabet+source text, trace cuts by card
positions, independently scatter/replay all states, learn exact encountered
meanings and read a fixed uncribbed English tail. Remove one meaning and
require UNKNOWN gaps with correct later state/letters. Check zero-cut and
two conflicting-bijection negatives. These are given-key propagation tests,
not a matched98-character recovery benchmark or blind/full fitted-key gate.

After PASS, generate the ONE literal D0/Q tuple and trace E1. Any0 cut rejects;
support>34 rejects all inventories, before another message/crib/source test.
Otherwise trace the other eight and check pooled support/zero for each N.
If any N survives, use only54's unchanged24 tablet first98 texts as E1 guesses,
derive cut/letter bijections, preserve unknown meanings through allnine streams,
mask imposed E1/24 transfers/other15 headers/W4-E5's20 prefix. Read every
distinct uncribbed span without joining gaps. Substantive FI/EN triggers
notice/Tier2; ordinary reencryption requires complete identified key/text.
No other words/seed normalization/Q inverse/rotation/framing/RNG-menu extension.

## Exact source-selection and input allowlist

Read-only selection consulted instructions/IDEAS/map and
notes/{SEEDED_SHUFFLE_PREFLIGHT_20261015,RECORDED_INVERSE_BOOKS_PREFLIGHT_20261015,
KEYWORD_ROTATE_CRIB_PLAN_20261015}.md. No payload or experiment during selection.
Root inspected the named source functions/pins before this preflight, not old
results/truth. Preserve this order rather than implying a Tier2 source freeze.

- scripts/tier1_seeded_dictionary_deck.py, SHA256
  24e52b13e83c0b9f5b5dc792459e1e702e0b640e12a2ea3473c4b7793b24b1f6;
  AST-extract only crc_bzip2/crc_oracle/removal_oracle, env math.
- scripts/tier1_lore_prefix_cuts.py, SHA256
  fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44;
  pure seeded_book only. Never import/run old actuals/controls.
- scripts/tier1_seeded_shuffle.py, source-only comparison, SHA256
  f0f7fdf2919e5d84c0f5320a39244a23465edc602b4d03b9eb3d9afb58b15c05.
- results/tier1_tablet_affine_20261016/generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86;
  firstfour public controls,24 actual cribs only after support PASS.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
  only after controls PASS, allnine already exposed/no holdout claim.

No private fixture/scratch/truth, broad scans, run_all, downloads/logins,
external posting/new threads. Commit compact scripts/receipts; ignored generated
bulk has source snapshot/SHA/size/regeneration. Update ledger/five lines,
README if material, map build/test/staged artifact budget, commit/push.

## Outcome - October16,2026

Four public given-key controls pass682 scatter/gather state events, all168
uncribbed tail characters and later known letters across intentionally unknown
meanings. CRC/oracle checks and all165 draw records match the retained second
implementations, including the final size1 draw in each permutation. These
are not matched98-character/blind recovery controls.

The only literal ASCII lumikki has BZIP2 CRC1955002028, seed1955002029,
state397209205 after D0 and378848463 after Q. The one actual E1 trajectory
has59 distinct nonzero cuts over98 events. Thus no stationary one-cut-per-letter
key with N<=34 can use this exact D0/Q tuple.0 other message trajectories,
source/crib comparisons, mappings, reading arrays or plaintext reencryption.
Scatter cut/state replay passes all98 actual events; it is not plaintext.

No expansion to other words, seed rules, shifts, frames or shuffles follows.
This does not exclude GAK, arbitrary D0/Q, lumikki under another encoding or
every game-RNG interpretation. No SIGNAL/full fitted gate credit/Tier2.
[Exact scope and reproduction](../results/tier1_continuous_seed_gak_20261016/INTERPRETATION.md).
