# Per-letter affine deck actions: next-screen preflight

Status: viable for exact conditional propagation, October15,2026. No actual
experiment or implementation yet. This is the proposed next Tier1 screen27;
start its about-one-hour implementation/run budget explicitly on continuation.
Global deadline remains October17 05:46:59UTC. Puzzle unsolved, no SIGNAL.

This changes the key model, rather than selecting another physical shuffle:
each small-alphabet letter p has independent a_p in1..82 and distinct b_p in1..82.
D0(x)=x+rho; T_p(x)=a_p*x+b_p mod83; D_t=D_previous composed with T_p;
emit D_t(0). The entire deck remains affine: D_t(x)=alpha_t*x+beta_t.
Output gap is alpha_previous*b_p, hence never0; this explains adjacent-repeat
avoidance inside text. Opaque c0 boundary, mod101, flatness and every observed
isomorph are not explained automatically. Same letter actions and reset across
allnine, c0 metadata, c1 first plaintext,15 header events carry. Canonical
EN27/FI30/EN31/FI34; order no longer ties letters to consecutive cuts.

Historical small03 used a_p=r*p+v and b_p=s*p+u (five global parameters);
its negative results and eight TONTTU rank gaps do not cover this model.
The map's original86 affine shuffles have one common fixed action/rank book,
also different. A read-only agent and root checked the named ledger/map scope;
no source/result audit, experiment, implementation, review or novelty claim.

Let g=2, verify order82 modulo83. Write A_p=log_g(a_p), B_p=log_g(b_p).
For each known event after the first:

    log_g(c_t-c_previous) = B_p + sum_q count_before(q)*A_q mod82.

Solve as exact affine spaces over F2 and F41, using CRT. Keep particular
solutions AND nullspaces. B=0 means b=1, not a forbidden zero gap. Distinct
b makes readout injective, so a common first ciphertext/common reset forces
one common first plaintext letter f. Omit the first-event equation; afterwards
beta=c1 and logalpha=A_f. If B_f is fixed later, rho=c1-g^B_f mod83.
This avoids a redundant rho search. Do not merge cribs with different forced
first letters or count shared-prefix equations as independent observations.

For continuation keep symbolic L=logalpha. At an observed nonzero gap with
logarithm z, a plaintext letter is universally forced only when L+B_p is fixed
to z in BOTH affine spaces: its coefficient vector annihilates every nullspace
vector and its particular value matches in each field. One such letter is
unique conditional on distinct b. Emit it, then L+=A_p; stop if none is forced.
Reject two universal matches or any forced B_p=B_q for different letters.
Do not guess merely possible letters, fill free actions, skip unknown positions
or call a linear solution space an existing injective key. At most41 independent
later equations arise from paired24/20 cribs; all27--34-letter action tables
necessarily retain unknown entries. Read conditional strings explicitly as such.
They alone supply neither a complete decoder nor SIGNAL. Substantive text must
lead to a valid identified-action/re-encryption check before promotion.

Suggested sequence: one group at a time, then pair compatible opening guesses
using common-key equations. Check all shared members. Early duplicate equations
are compatibility checks, not added evidence. Do not launch nonlinear key fitting
or optimize a score. Deterministic crib/action propagation is the authorized
Tier1 exception; the stopped inverse-frontier fitter stays stopped.

Implementation controls must precede actual access: four public complete known
key/text fixtures with enough known symbols to identify their tested actions;
literal83-card composition versus scalar alpha/beta, exact CRT consistency and
rank deficiencies, forced-value/nullspace and forced-collision tests, free unused
letter actions, Unicode, invalid/gap stop and header carry. These are public
implementation checks, not blind planted-key campaign gate credit.

Proposed root ownership: scripts/tier1_letter_affine_logs.py,
results/tier1_letter_affine_logs_20261015/, this note and notes/IDEAS.md.
Exact scientific allowlist: results/grimm_small_cribs_20261012/
{COMPACT_PREFIXES,ALPHABETS,RESULT,INPUTS,MANIFEST}.json; canonical
data/derived/messages.json only after controls. Context: AGENTS.md,
notes/{SOLVE_GOAL,IDEAS,SMALL_DECK_PHASE_SUMMARY}.md, data/research-map.json.
No other old results/raw/scratch/truth/private fixture, broad recursive search,
old module imports, run_all, downloads, external posts or new agents required.
Tier1 has no freeze/reviewer/map entry. Generated bulk stays ignored with pins.
