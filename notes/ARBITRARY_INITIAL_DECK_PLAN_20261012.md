# Crib constraints with an arbitrary initial deck

Status: COMPLETED; 1377 single partial fits, no joint key, no substantive text.
Exact result and parent reading receipt are in results/tier1_arbitrary_initial_deck_cribs_20261012/.
Hard deadline: 2026-10-14 18:45:18 UTC.

Use the exact EN27/FI30/EN31/FI34 small inventories and canonical letter
ranks p. Let D0 be ANY permutation of the 83 card labels. Each letter selects
j=s*p+u mod83, with s nonzero and every valid letter's cut nonzero. Emit D[j],
swap positions 0/j, then pull3: newD[i]=work[3*i mod83]. c0 is metadata;
reset to the same D0 before c1; carry the 15 header events into the body.
This removes the ordered initial-deck assumption from screen02. It retains
an affine cut table and fixed common shuffle, rather than free action fitting.

Normalize v=u/s and D0_normalized(k)=D0_original(s*k). Position scaling fixes
0, commutes with pull3 and conjugates all swaps. Thus all82 nonzero scales
are exactly equivalent over the complete encoder, not merely the tested crib.
Test every permitted v: 83-N per inventory. The 779 supported source/inventory
cases give 40,411 normalized classes, representing 3,313,702 admissible (s,u)
tuples. Keep the scale equivalence explicit; no complete key is recovered by
choosing s=1. Original position0 and label0 are ordinary; cut0 is forbidden.

Compile original emitted positions x_t from the known crib. A bijective D0
exists for that crib iff x_i=x_j exactly when observed c_i=c_j. Passing
derives only the injective partial assignments D0[x_t]=c_t. Do not fill the
remaining slots. Efficient rotating frame: I_t(i)=C_t(3^t*i), C0=identity;
k_t=3^t*(p_t+v); emit original position C_t[k_t], then swap C_t[0]/C_t[k_t].
Validate against independent literal83-card composition before actual use.

Keep all compatible single-crib maps. At the SAME inventory/v, join every
compatible G24/G20 source-crib pair, enforcing both x->card agreement and
card->x injectivity under ONE common initial deck. Record supported nominal
pair classes, individual-pattern preclusions, executed merges, conflicts and
compatible joint maps separately. Check every shared group member; repeating
the imposed ciphertext supplies compatibility, not independent confirmation.
The two cribs assign at most44 slots, so at least39 initial cards remain
unknown. Short sources remain short. Neither a single nor joint map is a
complete decoder or proof of the guessed plaintext.

Read continuations using ONLY identified inverse card assignments. For a
mapped card, j=3^(-t)*C_t^-1(D0^-1(c)), p=j-v. Out-of-inventory p or cut0 is
invalid. For an unmapped card, STOP_UNKNOWN_D0 BEFORE updating the state.
Do not jump over that stop, invent a gap update or branch-fill its position.
Inspect all distinct uncribbed prefixes, retaining all key/source origins.
Exact re-encryption of an identified prefix is separate from full/header/
body plaintext checks. Compatibility and early stops remain UNKNOWN; no
language score, unknown-deck solver or fitted-action completion is authorized.

Four NEW non-affine arbitrary planted decks and allowed v values must check
exact partial assignments, joint merges, all continuation letters and stop
states against their known full keys. Independent literal83-card composition,
rotating frame and full scale gauge, every original position, repeat/injective
conflicts, corruption, singular cut0 vs ordinary label/slot0, unknown-card
stop-before-update, metadata/common resets/header carry and sparse Unicode
packet guards are required. These are implementation controls, not blind
full-key recovery or completion of the fitted-recovery gate. Small preflight
math controls earn zero implementation-gate/actual credit.

Hashes owns only scripts/tier1_arbitrary_initial_deck_cribs.py and
results/tier1_arbitrary_initial_deck_cribs_20261012/ in its existing isolated
WT. Exact input allowlist: primary AGENTS.md, notes/SOLVE_GOAL.md,
notes/IDEAS.md, this plan, notes/{SMALL_ALPHABET_DECK_PLAN_20261012,
ARBITRARY_CUT_DECK_PLAN_20261012,ROTATION_SHUFFLE_ABA,MODULAR_SHUFFLE_EDGES}.md,
data/research-map.json; screen02 RESULT.json read-only; grimm_small_cribs_20261012/
{COMPACT_PREFIXES,ALPHABETS,RESULT,INPUTS,MANIFEST}.json. Canonical
data/derived/messages.json only after root approves held source/controls/
preparation. One actual run <=3600seconds; capped work UNKNOWN. Source,
settings, packet, AGENTS and SOLVE hold; mutable progress notes are provenance.
Bulk maps, joins and prefixes stay ignored/generated with raw/decoded pins
and regeneration commands. Compact summaries distinguish unread outputs.
No old execution/import, fitted solver, children/reviewers/map entries,
privatefixture/run_all/broad searches/downloads/Git/primary writes. Root
integrates the completed package and reads all distinct actual prefixes.
