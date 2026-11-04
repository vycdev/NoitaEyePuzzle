# LAWS997: frozen before framed Eye packet access

Start 2026-11-04T02:47:01Z. Primary memory is k=3, as motivated by the
published four-tick mask. k=0,1,2 are diagnostic nested bounds; no untested
k is excluded. A27/A30, nine reset bodies, output alphabet83.

FC_k means c_t=F(t,p_{t-k},...,p_t), a shared reset clock and fixed padding.
Clockless FC has no t argument. Progressive FC has c_t=rho^t G(window),
one fixed permutation rho of83 labels. An arbitrary group clock can have
unconstrained different group elements at different times; no single-generator
power law is claimed for that larger family.

SY_k is a deterministic Mealy transducer c_t=O(s_t,p_t),
s_(t+1)=T(s_t,p_t), with every word w of length k satisfying T_w(s)=T_w(s')
for every state pair. Equal k-letter histories imply equal pre-output states.
After startup SY_k is a clockless FC_k. A public reset clock may be added to
O, giving a CLOCKED extension; putting a free-running clock inside the state
does not preserve the defining all-state synchronization property.

BURST theorem: if plaintext differences are D, FC_k ciphertext differences
are a subset of the union of [d,d+k], d in D. For SY_k the same bound holds
when the plaintexts differ only at D, their starting states agree, and output
is emitted before transition. Agreement resumes no later than k+1 ticks after
the last edit. These are upper support bounds conditioned on plaintext edits;
they are not minimum ciphertext disagreement-run lengths. Injectivity in the
newest letter at fixed history forces the first plaintext/ciphertext fork to
coincide, but permits a one-tick burst, later cancellations, and identical
outputs from different histories. Ciphertext re-agreement alone does not
prove plaintext re-agreement or synchronization. Thus the ciphertext-only
burst test has minimum run1 and no nontrivial maximum: LAWS_POWERLESS.

An exact k+1 burst requires the additional property that output changes
whenever a single window coordinate changes, plus isolated single substitutions
separated by >k. Neither property is part of FC/SY. Injectivity of the entire
window would imply equal windows from equal output, but is impossible on the
full A^(k+1) window domain into83 labels for A27/A30 and k>=1.

SKELETON: only under the isolated-single-edit/noncancelling premise does the
published mask imply edits24 and32, with E1=W1 at every other position0..48.
Under FC3/SY3 alone, positions0..23 are equal if newest-letter injectivity
and common reset hold; position24 differs; no later equality of plaintext is
forced. The intended two-blank form is a synthetic source hypothesis, never
an inferred Eye plaintext fact. We screen it explicitly, without claiming it
was recovered.

COPY theorem (conditional source interpretation): a copied plaintext passage
including k preceding letters emits literal equal copies for clockless FC/SY.
For progressive FC the ciphertext relation is rho^d, d=target_start-source_start.
All observed partial relabellings must extend to powers of that one permutation.
Weighted transport edges x --d--> y put x,y on a common permutation cycle,
with positions differing by d modulo its length <=83. Graph cycle errors must
be divisible by that length and distinct labels need distinct residues. No
admissible cycle length is an exact rejection with original-coordinate edges.
Separate-component cycle construction certifies HOLD; unresolved packing is
UNKNOWN. Arbitrary clock F or arbitrary group elements have no such power law.

These copy tests are NECESSARY ONLY if the selected isomorphs really represent
copies of the same plaintext and preceding context. Isomorphic ciphertext
alone cannot establish this premise. FAIL therefore rejects that combined
interpretation, not all FC/SY ciphers. The true unconditional diagnostic is
clockless k0: a one-state/memoryless cipher has at most A distinct output labels.
The framed eyes reportedly occupy83; this is checked once after freeze.

Power:64 fresh FC3 progressive plants,64 unclocked SY3 shift-register plants,
64 ordinary996 arithmetic plants,64 generic shared-shuffle near-class deck
plants. Add16 independently certified block-preserving nulls of ordinary996
scalar plants. Supplied copied-source pairs are used only to check theorem retention;
Eye blocks use the fixed959 detector, never plaintext/key inference. Burst
truth retention must be100%; matching progressive/unclocked copy theorem truth
retention must be100%. Control pass fractions measure the specified predicate,
not general family exclusion. Seeds997010000+i source,997020000+i key,
997030000+i null. No learned threshold or retuning after packet access.
