#74 clock-dependent shared-shuffle GAK

Status: Tier1 preflight, October16,2026, before new control/Eye access.
Root owns this note, scripts/tier1_clock_shuffle_gak.py and
results/tier1_clock_shuffle_gak_20261016/. Helpers are read-only, own NONE.
Local deadline14:00UTC, actual cap60s; hard window deadline remains
October17 05:46:59UTC. No fitted optimizer, gate lowering or new Tier2 task.

## Single declared model / source pair menu

One literal: ASCII lumikki. Retain73's K0001 FI30 action order exactly:
LUMIK ABCDEFGHJNOPQRSTVWXYZÅÄÖ. This contains30 characters including SPACE;
rank r=1+index(ch). Read pre-event D[r], swap head0/r, then gather through
a0-fixed shuffle S_t: D_new[i]=D_swapped[S_t[i]]. Hold the emitted card at0,
so immediate repeats cannot occur with ranks1..30. No other alphabet,
rank offset, initial rotation, word, seed hash or update convention is tried.

Seed once per message to1+CRC32/BZIP2(ASCII lumikki) mod2147483646 =1955002029.
For EACH text event t, removal-sample the ascending nonhead positions1..82
to produce S_t[1..82], S_t[0]=0. Advance Park-Miller by16807 mod2147483647
before every draw INCLUDING size1; preserve binary64 sampling
-int(float(size)*(float(state)*-4.656612875e-10)). Exactly82 RNG advances/event;
the stream continues into the next event. There is NO initial-deck RNG sampling
and NO reseed per character/row. This is a guessed deterministic key expansion,
not a claim about the game's decoder. mvelzel's public lumikki CRC is the
literal's motivation, not evidence for this guessed schedule.

This differs from70's one stationary common Q and73's per-letter reset Q_r:
S_t depends on absolute event time, not which plaintext letter selected r.
No exact test/whole-family obstruction was found in the ledger/map/source-only
candidate inspection. Known static-bank negatives do not transfer to this rule.

Initial base B is ANY83-card permutation. Preserve c0 head-swap before c1;
equivalently effective E1[0]=c0, all other initial cards arbitrary. c0 is metadata,
c1 begins plaintext, header15 is decoded and state carries into body. All
messages would reset the same RNG phase atc1. Equal plaintext/actions/clock
phase with label-related effective decks yields a fixed label substitution.
Different c0 or shifted clock phases do not imply identical state/substitution;
this is not a blanket explanation of observed isomorphs, flatness or mod101.

Use ONLY the24 unchanged current-English-tablet L/S first98 guesses from54.
Compile original-slot traces under known source letters/S_t and require a
partial bijection between slots/cards, seeded slot0<->c0. A conflict rejects
that source under EVERY base deck. Consistency proves only E1 compatibility,
not a common base across allnine, complete key or SIGNAL. Unknown stays UNKNOWN.

## Controls and stopping

Before Eye input, four public controls with seeds74300..74303, firstfour
unchanged sources, arbitrary initial decks and c0=0/82/17/66. Append the fixed
tail THESE ARE THE SECRETS twice. Compare gather and inverse-scatter states,
outputs and token projections. Independently regenerate the continuous RNG
stream, verify82 draws/event and boundary states; full given-key inverse
must recover/re-encrypt all140 characters. Partial source mapping must recover
exactly encountered true slots and read only available correct tail prefixes,
stopping before ambiguity/invalid rank. Check no adjacent repeats plus both
bijection-negative toys. These are correctness controls, not a blind/full-key
recovery or continuation-usefulness gate. Allfour must pass before actual.

Actual E1 only:24 known-source checks, at most60s. If all contradict, stop
with certificates and0 reading arrays/other-message trajectories. If any
survive, retain partial effective E1 maps as UNCLEAR, not a solved decoder;
a separate common-base/nonce calibration plan would precede further recovery.
No branch search, unknown-action completion, source/keyword/frame expansion.

## Exact input allowlist

Context only: AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md,
data/research-map.json, this note, notes/CONTINUOUS_SEED_GAK_PREFLIGHT_20261016.md,
notes/ARBITRARY_LETTER_BANK_PREFLIGHT_20261016.md. Read-only selection helper
used only these named sources, no experiments/payload access/network/edits.

- results/tier1_arbitrary_letter_bank_20261016/PUBLIC_LITERAL_KEYS.json:
  2787B,SHA256 9f7471f6a08c80f390bc5f2a1b598b37d906a03d65d620079f79214197def9f5;
  only K0001 literal/action order; no old key cache.
- results/tier1_tablet_affine_20261016/generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08;
  E1 values ONLY after fresh controls PASS. Allnine historically exposed,
  no holdout claim.

No private fixture/scratch/truth scans, run_all, download/login/post/new threads.
Executed source and public control receipts preserved, generated bulk ignored
with SHA/size/regeneration manifest. Ledger/daily five lines, brief README,
map build/test/staged artifact budget, commit/push. No Tier2 freeze/reviewer/
research-map entry for a Tier1 compatibility test.

## Completed outcome

Completed13:07UTC: all24 source/model pairs conflict for EVERY base deck;
15 slot-two-cards and9 card-two-slots witnesses, all byc12. One uses c0/head
binding.0 compatible maps, other-message trajectories, reading arrays or keys.
Four public controls pass560 gather/inverse-scatter/token events and560
given-key recovered/re-encrypted characters;11,480 independently regenerated
RNG draws. Partial known-source novel prefixes0/0/6/0 remain only correctness
checks, not usefulness/blind recovery credit. Root checks all24 certificates/
2352 events. No SIGNAL. No new words, clock phases, source/frame expansion.
