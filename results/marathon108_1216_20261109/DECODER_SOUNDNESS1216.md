# Exact finite-host decoder

For a fixed orientation, the unknowns x[g] are the inverse shared glyph names.
They range over0..82 and satisfy a full83-variable all-different constraint,
including unobserved glyphs. Thus every satisfying assignment gives a complete
legal naming permutation, with no assumed unused-card order.

At each cell, invert that cell's public83-site atlas on x[g]. The two stencils
are injective maps of (letter,context) into slots0..80: either3a+q or a+27q,
with a in0..26 and q in0..2. The inverse channels recover those two integers;
slots81/82 are excluded by the letter/context domains. An element constraint
sets q to the current finite state's public context. A second exact element
constraint sets the next state from the current state and source letter. BOS
and every declared interior reset are enforced literally, with the same local
atlas clock as the full encoder. There is no special case at49.

Given any legal complete puzzle key and plaintext, assign its inverse names,
letters and states to these variables. It satisfies every channel, transition,
reset and all-different constraint. The preliminary image/Hall filter retains
it by ROOT_SOUNDNESS1216. Conversely, a CP satisfying assignment gives a legal
complete naming, source text and state trace that emit the ciphertext exactly.
The independently implemented C++ physical encoder checks every credited SAT
return used for recovery or an actual puzzle witness.

The outer finite menu contains exactly16 orientations. Complete UNSAT requires
each to be rejected by the proved necessary filter or a completed INFEASIBLE
CP result. A timeout, unknown/model-invalid result, interrupted child or unrun
orientation prevents UNSAT. A SAT model is returned only after complete legal
key construction and full scalar re-encryption. No prefix projection or
language score is used. The frozen scheduler gives each orientation cap/16;
no partial proof is reused as a completed rejection.

Twelve reduced complete key sets per qualified host independently enumerate
the two unknown letters and two orientations. Complete naming extensions are
quotiented only after checking that literal ciphertext/site equality patterns
agree; a matching partial bijection extends to all83 names. Decoder projections
are enumerated by blocking complete source strings, avoiding an enumeration of
unused naming completions. These finite tests and the proved BOS/cipher/state
faults validate implementation; the equations above supply the general model
equivalence argument.
