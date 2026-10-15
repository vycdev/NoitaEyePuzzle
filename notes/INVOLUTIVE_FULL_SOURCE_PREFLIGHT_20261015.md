# Full-source cribs for involutive deck actions

Status: completed Tier1 NOTHING at11:42:15UTC,October15,2026. One19.047s
actual run,0 keys/text. All1,007,864 windows checked;12,175 pattern survivors
all force a forbidden zero active cut under full flip. Root owns screen38.
About-hour budget11:38--12:38UTC was met. The global
deadline remains October17 05:46:59UTC. Read-only helper owns no paths.

Start with a necessary property of any fixed letter-action deck encoder
D_new=D_old composed with A_p, read D_new(0), where every A_p is an involution
and the A_p(0) are distinct/nonzero. At plaintext indices t,t+1 with t>=1:

    plaintext[t]==plaintext[t+1] iff ciphertext[t-1]==ciphertext[t+1].

Indeed A_p A_q(0)=0 iff A_q(0)=A_p(0). This tests complete candidate text
without a starting deck or numeric rank guess. It includes inclusive prefix
reversal and the following physical action: emit D[j_p], rotate left j_p,
then reverse all83 cards. Set E(i)=D(i-1), U_p=j_p+1. Then emit E[U_p] and
E_new(i)=E(U_p-i), with nonzero distinct U. This fits no adjacent repeats;
other observations are not automatically explained.

Use complete E1-length windows of the existing Finnish Kalevala PG7000 only,
in the same L/S normalizations declared by31. L retains only uppercase NFC
A-Z/ÅÄÖ; S replaces maximal other runs by SPACE and trims endpoints. FI30
membership remains A-Z,ÅÄÖ,SPACE; order does not set U. No new translation,
source repair, extra phrase guesses, source wrapping or source variants.
Common reset, c0metadata/c1text/header15carry; allnine are already exposed.

First compare the exact adjacent-double bit pattern over all full windows.
Only surviving windows justify the rotate/flip equation stage. For a full
known plaintext, hidden initial card coordinates satisfy

    X[c_t] = sum_(s=0..t) (-1)^s U[plaintext_s] mod83.

Repeated cards impose homogeneous linear constraints. Preserve the exact
solution space, reject universally forced zero/colliding active cuts or
colliding observed card coordinates. Scale is a gauge; U[first letter]=1
is permitted only after its nonzero condition is checked. Never assign free
coordinates, unused letter actions or missing card meanings. On other
messages, derive a letter only when its edge/action identity is universal;
retain UNKNOWN positions and phase. A necessary-test pass is not a key.
Readable uncribbed text still needs a reproducible valid action/key check.

This is not13's unshuffled translation: flip changes orientation every event.
27 allows arbitrary per-letter affine actions but fixes the initial book to
an affine numeric one; its ciphertext-gap log equations do not cover arbitrary
B.32/37 use short cribs or literal B, not this whole-source constraint.
31's whole-source insertion test has a different action/necessary equation.
This is a new direct source/action combination, not a claim of a new family.
No stopped fitter, nonlinear completion or cap extension is authorized.

Exact scientific inputs:
- data/reference_texts/kalevala_finnish_pg7000.txt,658382B,
  SHA25623e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631.
- data/derived/messages.json,834847B,
  SHA256b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Source-only context: AGENTS.md,notes/{SOLVE_GOAL,IDEAS,SMALL_DECK_PHASE_SUMMARY,
KALEVALA_INSERTION_PREFLIGHT_20261015,LETTER_AFFINE_LOG_PREFLIGHT_20261015,
ARBITRARY_ROTATE_DECK_PLAN_20261013}.md,data/research-map.json and
scripts/tier1_kalevala_insertion_source.py. No imports/execution of old actual
modes, broad raw/results/scratch/truth search, private fixture, run_all,
download/login or external posting. New bulk stays in ignored generated/.

Before actual source/canonical access, test four public known-key FI30/EN27/
FI34/EN31 fixtures: independent literal decks versus coordinate equations,
exact equality-pattern filter, known-text rank/gauge recovery and tail
projection, inconsistent coordinates/actions, unknown gaps and free unused
letters. These are given-key propagation checks, not blind fitting credit.
Tier1 has no freeze, reviewer or research-map entry. At most300s actual work
inside the screen budget; any unvisited window remains UNKNOWN.
