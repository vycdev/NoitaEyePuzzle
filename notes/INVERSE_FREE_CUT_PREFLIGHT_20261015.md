# Inverse deck with arbitrary small letter cuts: screen28

Status: COMPLETED NOTHING at09:34:16UTC, October15,2026. Every message
requires>34 cuts for every affine initial book; no stage2 needed or crib access.
The initial Tier1 two-stage direct-codebook plan follows.
Budget starts09:32:24UTC, ends10:32:24UTC at latest; global deadline
October17 05:46:59UTC unchanged.
Stage1 is a deterministic support precondition, not a statistical reading test.
Only if support fits a declared inventory does stage2 derive the letter/cut
table from source cribs and read continuations. No fitted-key search or new Q.

J(0)=0; J(x)=x^-1 in F83 otherwise. A letter p has arbitrary injective cut
b_p in0..82 (no consecutive-rank/offset assumption). Emit D[b_p], then
Dnext[i]=D[b_p+J(i) mod83]. Allow every affine initial deck D0[i]=s*i+rho
mod83, s nonzero; even permit independent s/rho for each message for stage1.
c0 metadata, c1 first text, header15 carries. No body reset or source repair.
Small inventories EN27/FI30/EN31/FI34 require at most27/30/31/34 used cuts.
The first cut0 and unused zero-cut letters are allowed; a later zero cut emits
the previous card and is contradicted by the actual no-repeat corpus.

For fixed ciphertext the cut at every step is uniquely D^-1(c). With initial
s=1, after the first event D1[i]=c1+J(i), independent ofrho. Derive the later
cut trajectory once per message. General initial slope s alternates a coordinate
scale: later textindex t odd uses s*b_t, t even uses s^-1*b_t. The first cut
may add a label to support but cannot reduce it. Check all82 slopes before
claiming a bound. Literal positive/zero/parity controls precede canonical access.
If any message needs>34 later cuts for every slope, no arbitrary small cut
codebook can decode that message with an affine initial book, even if message
initializations differ. This is a declared-initialization family obstruction,
not a general inverse/GAK exclusion or a claim about arbitrary83! initial books.

Prior exact coverage checked in IDEAS/map/phase summary:07/08 used swap/rotate
pull3;06 used affine rank cuts and a scaledinverse/conjugated initialization;
14--20 used prescribed/arbitrary books with rank-derived cuts. No arbitrary
inverse-J cut support closure was found. This drops the small-plaintext-rank
assumption rather than adding another keyword or shuffle to a failed menu.

Root owns scripts/tier1_inverse_free_cuts.py and
results/tier1_inverse_free_cuts_20261015/, this note and notes/IDEAS.md.
Stage1 scientific input is ONLY data/derived/messages.json (existing exact pin).
Context: AGENTS.md, notes/{SOLVE_GOAL,IDEAS,SMALL_DECK_PHASE_SUMMARY,
ARBITRARY_INVERSE_DECK_PLAN_20261015}.md and data/research-map.json.
Stage2, only if viable, may read the exact pinned
results/grimm_small_cribs_20261012/{COMPACT_PREFIXES,ALPHABETS,RESULT,INPUTS,
MANIFEST}.json; record a separate stage2 implementation before access.
No old imports, other results/raw/scratch/truth/private fixture, broad search,
run_all, downloads or external posts. Generated trajectories remain ignored
with hashes/regeneration. Four public known-cut/key/text implementation controls,
independent card-position replay, rho invariance, every slope's parity identity
and first/later zero checks precede one actual gate. No p-value/null, freeze,
independent reviewer or map entry. A support pass is viability, not SIGNAL.
