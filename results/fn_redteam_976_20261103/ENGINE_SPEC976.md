# Independent short-rule puzzle engine, step 976

Physical definitions come from the permitted step949 Python/C++ model, not
`fnc972_engine.cpp`, `fnc972_native.py` or `fnc972_rules.cpp` (none was read).
The six named rules and canonical word periods are those in 972 ENGINE_SPEC.
A27 and A30 use the historical a-z/[äöå]/SPACE indexing. The 83-label naming
is a free injection `q[label] = initial site`; it absorbs the initial route.
Each reset body emits from floor(83*((letter + previous-three-plus-ones) mod A)/A),
then applies the +1 deck pull and the delayed-three letter's site involution.

The production engine is a **single joint constraint search**. It maintains:

* all supplied crib paths, including paths beyond a blocked earlier path;
* nine independently reset plaintext frontiers;
* one shared initial-site injection and its inverse;
* six partially assigned canonical word coordinates.

A known path is traced backwards from its reader to an initial site. Computed
suffixes are retained; a blocked path watches one unbound action coordinate.
It resumes when that coordinate is bound. Its computed suffix used only
ancestor assignments, so descendants cannot invalidate it. A finished path
forces the label's initial site. Injection conflicts reject immediately.

At every node the body frontiers also propagate. Crib characters force sites;
a bound label is traced forwards from its initial site and must reach a reader.
For an unknown label, every reader is traced backwards. When these traces are
fully determined, unoccupied candidate sites are intersected across all current
frontiers carrying that same label. These are exact necessary constraints.

The next variable minimizes domain size divided by one plus its constraint
count. Word coordinates use the number of waiting known paths; initial-label
sites use the number of current matching frontiers. Thus word and naming
branches share one search, with no crib-only search followed by a reader search.
Counters distinguish naming branches before/after the pending known-path store
empties; the finite controls and L1 A27 replay exercise early naming branches.
No copied-span ties, language score, corpus window or plaintext prior is used.

Every branch iterates every legal value in ascending numeric order. At a full
text leaf, any unneeded word coordinates are enumerated. Unemitted labels get
one lexicographic matching onto unused sites. All such alternative matchings
change no emitted label or plaintext, since pulls depend on sites/letters and
never on names. Reduced controls enumerate **every** matching instead.

Every leaf receives full literal forward-deck encryption in C++, then separate
Python forward-deck encryption using the allowed 949 order definitions. All
nine bodies and all 1,027 emitted characters must agree exactly. Complete key
and plaintext sets, rather than counts or scores, are compared with 972.

A real steady-clock cap returns UNKNOWN; exhaustive zero returns EMPTY. No
node cap is used. The large emergency witness limit is also non-exhaustion.
The joint tree depends on previously inferred letters and shared naming, so
its remaining size and explored fraction are not known. A longest frontier is
only a search-progress diagnostic, never an estimate of remaining runtime.
Canonical word-domain sizes are not a denominator for this joint tree.

The initial complete-word, provenance, frontier-only and unweighted watched
implementations were development experiments. Their task-owned sources and
logs are retained. They are not the 1x solver. The production source hash,
framing, caps, selected old wrong cribs and escalation rule are sealed before
any 1x truth census. No blind owner-gate credit is claimed for this pilot.
