# Conditional covariance and read-side forgetting

Decks map sites to labels. The persistent update in every new arm is D <- D U_a,
with the same immutable TC8 U_a for every occurrence of a. Registers contain
decoded plaintext or finite keyed category states only. Their transitions never
read deck labels or previous output values. Frames Q(z) act only at emission;
neither a chart nor its previous-output exclusion is retained in D.

If E = sigma D, z_E = z_D and last_E = sigma(last_D), the frames have the same
positional permutation. The previous labels occupy the same chart position, so
the exclusion swaps the same two positions. Outputs are sigma-related and the
new decks satisfy E U_a = sigma D U_a. Reader registers update identically.
Induction proves infinite isomorph covariance on every common continuation from
such related starts, for every legal key. A nonidentical initial previous face
needs explicit compatibility; register merging alone is insufficient.

LF4 is decodable although its derivation uses the UPDATED four-input tuple:
read index a + (h1+h2+h3-2a) = h1+h2+h3-a mod A is a permutation of a.
GC4 uses the UPDATED class bit. The current class is constant among inputs whose
reader sites can be swapped together. The two class supports are disjoint, so
the complete effective bank is still one permutation, computable before decoding.
The other frames are explicitly compositions of fixed swaps. Exclusion replaces
one active-bank face with the first positional nonreader, preserving injection.

Before the related-start condition is reached, a finite isomorph exists exactly
when all output arrows extend one partial injection (equivalently, the two words
have equal equality kernels). Covariance is conditional, not a guarantee that a
24-character copied phrase retains 24 characters. The six empirical floor
frequencies therefore remain a separate gate. No arm claims unconditional
isomorph retention between arbitrary auxiliary states.

Distinct persistent decks never coalesce: right multiplication is invertible.
Read-side merger can nevertheless restore equality if the persistent relative
permutation fixes the transported active readers, and previous-output states
are compatible. The toy isolates that possibility with the same persistent deck
after an equal-length different prefix: a nonidentity common action swaps two
nonreader sites. All input branches still apply that action; it is never reset.
Thus this is a concrete read-side witness, not a full-deck merger claim.

The sealed toy rule uses N5/A2 (GC4 N7/A4), all label permutations, all two-letter
reachable starts and all next inputs for equivariance. For returns it chooses
the lexicographically first distinct three-letter prefix pair with an output-
distinct next reader bank, then exactly counts all common iid continuations
through lag12. Early mean is lags1--4 and late mean lags9--12. A survivor must have
zero covariance errors, a positive late-minus-early return difference and a
positive, nondecreasing complete-pair merger probability. Return occupancy itself
need not increase at every individual lag. No uniform83-site or source-independent
return law is asserted. Key samples and starting prefixes are part of the toy law;
they are not all possible keyed tapes or a population fit.
