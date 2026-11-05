# Exact parity-port swap circuit

All indices are zero based. Composition is `(f composed g)(x)=f(g(x))`.
The public cycle is `C(x)=x+1 mod n`. Every admitted action has the form
`U_c=tau_c composed C`, with tau_0 identity and each other tau_c a public
transposition. A body starts from the arbitrary permutation D_0, emits
`D_t(bank[a_t])`, and updates `D_(t+1)=D_t composed U_(class(a_t))`.

Put `E_t=D_t composed C^(-t)`. Then

`E_(t+1)=E_t composed (C^t tau_c C^(-t))`.

Thus the default TOPDECK transition conditionally exchanges E_t entries at
`t+1` and `t+4` modulo83. PORT7 and PORT10 replace the second endpoint.
Output is `E_t((bank[a_t]+t) mod83)`. Every other card variable is literally
shared with the preceding clock. The three-class reduced qualification uses
the same identity with the union of the two transpositions' endpoints.
This is an exact coordinate change, not an approximation or a fitted action.

The initial entries are all-different variables over all n glyphs. One
source-rank variable selects each observed glyph from the public bank. Its
rank class controls the public swap. H27 adds exactly one shared binary
variable per source letter and an element constraint selecting that bit.
Every body reuses the same initial permutation. Equal whole ciphertext
prefixes can share source variables and card circuits: under any fixed legal
key, bank injectivity gives one source letter for an observed output, so
induction makes their source prefixes and states equal. No source-copy
premise is needed for this merge.

Each satisfying circuit model produces one initial naming, one H27 map when
applicable and every source rank. Literal physical deck re-encryption checks
all bodies. After emission the complete source assignment is forbidden and
solving resumes. Therefore no unused naming completion or unused class bit
can duplicate a plaintext class. Only INFEASIBLE after all emitted classes
are blocked establishes COMPLETE. UNKNOWN or a time limit is unresolved,
even if no class has yet been found. The finite solver's branches are not
comparable to the chronological engines' DFS node counts.

For a genuine copied source word, both entering decks right-compose the
same successive updates. Hence the relative output map
`D_right composed D_left^(-1)` remains constant throughout that word. This
explains native copy transport for every menu member. It does not make an
accidental detected isomorph into a plaintext certificate, and no such
assumption enters the circuit.

Qualification compares entire plaintext class sets against every7!/8!
physical naming (and all2^3reduced H27maps), including multi-answer packets.
Four full-size supplied-key controls and independent literal witness replay
check the coordinate convention. None of these controls is an unknown-key
recovery gate.
