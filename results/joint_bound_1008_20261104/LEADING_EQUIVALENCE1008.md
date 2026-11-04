# Post-seal leading-symbol equivalence in the frozen A4 puzzle model

This explains a reported synthetic recovery ambiguity. It changes no solver,
success rule, historical grade, gate eligibility or Eye authorization.

Use the independent physical-card notation in `scripts/tol1001_physical.py`.
The action word is (x,k,0,0), there are A letters, and b=(a+k) mod A. Letter a
is read at physical site r_a=2b. The physical bank is the A even sites
0,2,...,2(A-1). For b nonzero the A4 movement first undoes the bank rotation
by b+x and then advances the physical position by -1. Consequently the card
just read moves to

    M_a(r_a) = (2((-x) mod A)-1) mod 83.

This site is independent of a among the A-1 letters with b nonzero. The b=0
letter has its separate pure-advance action and moves its reader card to82.
When x=0 that also agrees, so all A letters share the same post-read site;
when x is nonzero the exceptional letter is a singleton for this construction.

Let h map ciphertext labels to their initial physical card sites. Suppose the
first letter is a, and choose any beta with M_beta(r_beta)=M_a(r_a). Define

    h' = inverse(M_beta) composed with M_a composed with h.

This is a legal83-card permutation. The original first output label y satisfies
h(y)=r_a, hence h'(y)=inverse(M_beta)(M_a(r_a))=r_beta. The first output is
therefore unchanged. After the replacement action, the entire deck is

    M_beta composed with h' = M_a composed with h,

identical to the original post-first-letter deck. Every subsequent plaintext
letter and ciphertext output can remain identical. Conjugating h' back through
the fixed keyword's chart gives a legal engine naming q'; the action word does
not change. This is an exact physical construction, not a language guess.

All nine933reset bodies share their first plaintext letter and first output
label. The same transformation therefore applies to all nine bodies together.
For the nonexceptional case there are at least A-1 legal leading choices
(all A when x=0), each differing only at position0 of those nine bodies. A
different choice changes9of1027characters, preserving1018/1027=99.12366%.
Whether the alternative is inside a particular tolerant crib's answer set
still requires its actual per-path error costs to fit that crib's budget.

Observed post-seal examples are the e2 pilot plant1 and A27 ladder plants0and2:
their selected nonexact witnesses differ from the planted texts at precisely
these nine position0coordinates, with the same action word. Full physical
replays and residuals are certified by PILOT_EQUIVALENCE1008.json and
LADDER_EQUIVALENCE1008.json. The planted a values in those cases are
nonexceptional. This proves their model plaintext class is nontrivial.

The task's frozen pilot and ladder require exact text and corrections. Those
grades stay unchanged even though this alternative exceeds the owner's98%
recovery threshold. A fresh equivalence-aware intermediate protocol would be
new work; this posthoc proof supplies no gate or Eye-run credit here. The
separate latent suffix naming caps remain computational failures, not an
identifiability proof for their entire search trees.
