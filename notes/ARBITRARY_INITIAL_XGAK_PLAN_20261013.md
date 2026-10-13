# Letter-specific actions with arbitrary initial decks

Status: COMPLETED; no paired-opening key or substantive plaintext.
Exact results and parent reading are in results/tier1_arbitrary_initial_xgak_cribs_20261013/.
Hard deadline: 2026-10-14 18:45:18 UTC. No extension.

Use the unchanged EN27/FI30/EN31/FI34 memberships. Two declared action-order
rules are separate Tier1 pairs: CANONICAL (the inventory order), and LUMIKKI
(stableunique of that literal uppercase word followed by the inventory).
The word is a hypothesis based on mvelzel's lowercase lumikki finding;
developer key/case choice is unverified. No new plaintext inventory or padding.

Let q be a character's action-order rank. The initial83-card D0 is ANY
permutation. Select j=s*q+u mod83; emit D[j], swap0/j, then apply the
letter-specific pull: newD[i]=work[3^(q+1)*i mod83]. Require s nonzero and
all valid letter cuts nonzero. Every bank fixes0, holding the last emitted
card and preventing adjacent text repeats. c0 is metadata; common reset
before c1; the15 header events carry into the body. No body reset.

Position scaling commutes with every multiplicative bank. Normalize v=u/s
and D0_normalized(k)=D0_original(s*k), covering all82 nonzero scales exactly.
For each order/inventory, test every83-N admissible v. Each order has40,411
supported source/v classes (3,313,702 represented cut parameter tuples), and
2,093,035 supported nominal G24/G20 joins. Count the two orders separately.

Compile emitted original positions from each known crib. In a rotating frame,
I_t(i)=C_t(phase_t*i): k=phase_t*(q+v), emit C_t[k], swap C_t[0]/C_t[k],
then phase*=3^(q+1). Equality-pattern equivalence with observed cards is
necessary and sufficient for existence of a bijective initial deck on that
crib. Passing assigns only those initial slots. Join all compatible opening
pairs at the SAME order/inventory/v, enforcing slot and card injectivity.
Check every group member; reused starts are not independent confirmation.
No missing deck assignment or action is filled. Joined cribs leave at least
39 initial slots unknown and do not identify a complete key.

For a mapped card, inverse position gives j and q=j-v. An invalid rank/cut
stops before update. An unmapped card is STOP_UNKNOWN_D0 before update;
never bridge that stop with a guessed state. Decode allnine conditional
prefixes, retain known contradictions and underidentified cases separately,
and re-encrypt identified prefixes. Deduplicate exact strings for reading,
preserving every map/source/message origin. Distinguish supplied/shared
opening echoes from additional plaintext; readable names alone are no SIGNAL.

Screen09 used one common pull3 bank and arbitrary D0. Screen04/05 used these
letter banks but only ordered D0 rotations. Neither negative transfers to
this new bank/initial-deck leaf. Check the exact ledger/map before executing.
This is a finite XGAK-style action bank, not an arbitrary per-letter shuffle
table, new mechanism claim or fitted unknown-key recovery campaign.

Before actual input: four NEW non-affine arbitrary-deck fixtures per order
(eight total) must check exact partial/joint assignments, literal83-card
updates versus rotating frames, every intermediate position, scale gauge,
known continuation and first-unknown stop state, invalid/slot0/card0 cases,
collisions/corruption, metadata/common reset/header carry, and Unicode/sparse
source schema. Do not reuse09 fixtures as fresh controls. Preserve any failed
source epoch. No blind/full-key recovery-gate claim from partial controls.

Hashes owns scripts/tier1_arbitrary_initial_xgak_cribs.py and
results/tier1_arbitrary_initial_xgak_cribs_20261013/ in its existing isolated
WT. Exact read allowlist: primary AGENTS.md, notes/SOLVE_GOAL.md,
notes/IDEAS.md, this plan, notes/{ARBITRARY_INITIAL_DECK_PLAN_20261012,
LETTER_POWER_DECK_PLAN_20261012,LUMIKKI_ACTION_DECK_PLAN_20261012}.md,
data/research-map.json; screen04/05/09 RESULT.json and09 source text only
(no old execution/import); grimm_small_cribs_20261012/
{COMPACT_PREFIXES,ALPHABETS,RESULT,INPUTS,MANIFEST}.json. Canonical
data/derived/messages.json only after final held source/control/preparation
and root launch. One actual run <=3600seconds; capped work UNKNOWN.
Source/settings/packet/AGENTS/SOLVE hold; progress notes are provenance.
Generated maps/joins/prefixes have raw/decoded manifests and regeneration
commands. No privatefixture/run_all/broad searches, fitted solver, children,
reviewers, new research-map entries, download, Git or primary writes. Root
integrates the completed result and reads every distinct conditional string.
