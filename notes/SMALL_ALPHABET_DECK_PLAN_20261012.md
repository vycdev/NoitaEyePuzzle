# Finite small-alphabet deck crib search

Status: four Tier1 screens completed; no complete key or readable output.
Eight rank-deficient short-crib cases remain UNKNOWN. Search remains active.
Start2026-10-12 18:45:18UTC; hard stop2026-10-14 18:45:18UTC if no credible
readable plaintext appears. Historical P83 results remain unchanged.

The plaintext orders are literal EN27 (A..Z then SPACE), FI30 (A..Z then
U+00C5,U+00C4,U+00D6,SPACE), EN31=EN27 plus.,!?, and FI34=FI30 plus.,!?.
These four inventories share an ordering rule; none is an83-character set.
Case convention is whole-source NFC, uppercase, NFC before taking the fixed
group prefix. No punctuation removal, padding or invented source continuation.

The selected source packet has219 unique(group,text) hypotheses:100 A14-
normalized Finnish Grimm titles,65 Finnish Kalevala prefixes,38 existing
short sourced-lore windows and16 generated greetings/lore guesses. Origins,
source-case rules and short lengths remain explicit. Eligibility across the
four inventories is99/145/130/188. These are source counts, not decryption
trials or new evidence that any source was selected by the developers.

New tests must declare initial83-card deck, per-letter position action, read
and update timing, c0 handling, reset and header carry. c1..24 and c1..20
are shared runs including15 header events; c0 differs. Repeating the imposed
opening in its three group members is compatibility, not independent proof.

Prefer an action class with an analytically identifiable complete key. Derive
all surviving keys from the crib, check every known event in each group, then
read all nine continuations and verify ordinary re-encryption. Unknown action
entries and invalid plaintext positions remain visible; do not complete them
arbitrarily. Arbitrary per-letter83-card shuffle tables are underidentified
by these cribs and are not a new fitted-solver campaign.

Model preflight selected one complete affine-action attack. StartD0(i)=i+rho
overF83. A letter of fixed small-alphabet rankp selectsT_p(i)=a*i+s*p+u;
right-compose the deck withT_p, then emit its position0. Requirea,s nonzero
and s*p+u nonzero for every valid plaintext character. For t>=1,
d_t=c_(t+1)-c_t=a^t*(s*p_t+u). For each a=2..82, two distinct later crib ranks
identify s,u, thenrho follows fromc1. Check the entire crib in every group
member. Constant later cribs leave s,u unidentified. Preserve every surviving
complete branch; no arbitrary letter-action entries or fitted permutation.
The inverse returns ranks0..82; ranks outside the small plaintext inventory
are invalid and must not be reduced modulo its size. Full header carries.

The a=1 static subfamily is already precluded by the prior interval-width
certificate (requires>=40, these inventories have at most34). Skip it with
zero new Eye-test credit. The old86 affine shuffle menu fixes a different
rank book and body/reset assumptions, and does not exclude arbitrary offsets
in this new class. This is an analytical attack on a narrow affine-deck
subfamily, not a new general GAK theory, flatness/mod101 explanation or claim
that observed numerical isomorph maps are affine.

A second proposed top swap then leftrotate1 was cancelled BEFORE testing.
For a return gapd<83, the unselected old card stays away from swap-anchor0
and moves left1 each event, so its required read rank is83-d. The old cropped
first-eight orbit receipt has76 distinct such ranks for its83-cycle case,
already exceeding all four small alphabets. Those internal transitions also
belong to the c1/header-carry full streams. This reuses a known certificate;
it supplies zero new actual checks and does not exclude all swap/shuffle decks.
The subsequent fixed-hold/interior82-cycle candidate was also cancelled
prelaunch: the existing CYCLE82 theorem quantifies arbitrary common reset
decks and nonheld support sets<=35 for one82-cycle, and requires>=36 on these
same1027 marker-omitted events. All four new plaintext inventories have<=34.
This is historical proof reuse, not a new screen or a claim about other cycle
structures. The second selected attack is fixed-hold swap with literal pull3.
D0(i)=i+rho, j_p=s*p+u mod83, s nonzero and j_p nonzero for every valid letter.
EmitD[j_p], swap its card withD[0], then newD[i]=work[3*i mod83]. The hold0
stays fixed; the other82 positions form two41-cycles. Latest output stays at0,
which no valid letter selects, giving universal no-repeat between text events.
For eachrho0..82, observed cards uniquely determine selected ranks and swaps;
two distinct known letter ranks identify s,u. Check every known event in all
group members. The complete(rho,s,u) key predicts allnine continuations.
Outside-alphabet ranks remain invalid; a constant crib is underidentified.

This is the historical fixed-hold swap mechanism with a new finite analytical
key rule, not a novel cipher claim. The existing arbitrary-base support bound
closes<=24 only; the one82-cycle bound does not cover two41-cycles. Earlier
keyword-columnar/literal-key/c0-text trials used different actual rules.
No old negative is transferred merely because all rules manipulate a deck.
Meaningful synthetic implementation controls precede any canonical access;
Tier1 requires no independent review, freeze or research-map node.

Sourcecompiler owner: existing codebook worktree, scripts/prepare_small_plaintext_cribs.py
and results/small_plaintext_cribs_20261012/. Exact allowlist is recorded in IDEAS.
Root owns this plan/ledger and integration. Deadline applies to all work.

Hashes owns scripts/tier1_small_affine_deck_cribs.py and
results/tier1_small_affine_deck_cribs_20261012/ in the existing hash worktree.
Exact named input allowlist and controls are in IDEAS. No alternate keyword,
initial-deck permutation, nonce rule, alphabet order or reset/menu is added.

Geometry owns scripts/tier1_small_fixedhold3_cribs.py and
results/tier1_small_fixedhold3_cribs_20261012/ in its existing isolated WT.
The same source packet and canonical framing are used. No permutation fitting
or multiplier menu is added;3 is fixed before testing (three-eye motivation
is an unsourced theme hypothesis, not evidence of developer choice).

Third selected attack: letter-dependent affine position actions
T_p(i)=(r*p+v)*i+(s*p+u),D0(i)=i+rho, right-compose then read0.
Require r,s nonzero and both a_p=r*p+v and b_p=s*p+u nonzero for all valid
letters. This extends the first action law with a letter-dependent multiplier;
r=0 is the already tested constant-multiplier slice and is not new credit.
Let q=u/s and R_t=d_t/d_(t-1),t>=2. Solve the full lifted linear system with
row[pprev*pcur,pcur,-R_t,pprev,1] and RHS R_t*pprev for(r,v,q,w,z).
Require w=r*q,z=v*q. When rank5 identifies all variables, recover
s=d1/[(r*p0+v)*(p1+q)],u=s*q,rho=c1-(s*p0+u), then verify the entire crib.
An inconsistent lifted system contradicts the selected law. A consistent
rank<5 system is UNKNOWN for this attack; nonlinear constraints might still
identify a key. Six-character TONTTU cannot furnish five ratio rows.
No arbitrary completion or rank-deficient fitting is authorized.

Codebooks owns scripts/tier1_small_letter_affine_deck_cribs.py and
results/tier1_small_letter_affine_deck_cribs_20261012/ in its existing WT.
Four fresh meaningful implementation controls precede any canonical access;
the earlier tiny math examples are not those controls. Same219 cribs/four
inventories/c0metadata/headercarry, no new source, initial-deck or framing menu.
Continuation ranks outside the alphabet invalidate a complete text decoder;
if an extended invalid rank makes a_p zero, retain the remaining positions as
unreachable/UNKNOWN rather than dividing by zero or inventing state.

Screen04 and its exact owned paths/allowlist are recorded in
LETTER_POWER_DECK_PLAN_20261012.md. Its letter-specific power bank also
produced no crib key. The full four-screen evidence is in IDEAS.
All four start from the restricted D0(i)=i+rho family. These results are not
exclusions of arbitrary keyed initial decks or GAK/XGAK action tables.
Next selected direction is one LUMIKKI-keyed letter-action rule plus a
separately validated Finnish prose-crib supplement; no new run has begun.
