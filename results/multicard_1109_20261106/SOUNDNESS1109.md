# MULTICARD1109 soundness and exactness scope

A reset deck is a bijection from public slots to glyphs. Let N(g) be the initial slot of glyph g, B(a) the rank-a bank site, and U_0,U_1 the two public right-composed actions. After a parity word p_0...p_(t-1), the initial origin emitted at t is P_t(B(a_t)), where P_t=U_p0 composed ... composed U_p(t-1) and p_t=a_t mod 2. Both rank parities are available.

For observation offsets 0,d, the exact tuple seed is

    {(B(a), U_(a mod2)(x)) : a in ranks, x in R_(d-1)}.

R_(d-1) is the exact unrestricted single-card read-origin union after d-1 actions. The intervening source ranks have no observations in this two-fact projection, so each common action word is possible. For offsets 0,d,e, take the exact pair relation for offsets d,e at clock d-1, apply U_(a mod2) to BOTH suffix origins, and prepend B(a). This constructs precisely the possible triples, including repeated origins: there is no independent-word substitution between cards.

For any tuple seed S, the exact relation after s earlier actions obeys

    S_0=S; S_(s+1)=diag(U_0)(S_s) union diag(U_1)(S_s).

Prepending either public action enumerates exactly every common prefix word. This recurrence, the pair seed and the triple reduction prove the relation tables by induction. The implementation stores every within-body pair and triple, with the full maximum 136-clock body window. Identical suffix relations share tables by their complete rows, not by a hash-only identity. Once every tuple of each present equality partition occurs, that union is invariant under either diagonal permutation, so all subsequent tables equal it. Missing equality partitions remain missing.

Every physical whole-message witness supplies one tuple from each relation and one globally injective N. Generalized arc consistency deletes an N(g) edge only when no tuple supports it with the other current naming domains and the glyph equality partition. The factorization shortcut is exact: in each equality partition the stored relation is a subset of the Cartesian product of its coordinate marginals; equality of the counted cardinalities proves equality of those sets. Equal-glyph coordinates must be equal, and distinct-glyph coordinates must differ. Exact matching deletes only edges belonging to no perfect matching. Tier B is the inherited source/parity, observation and origin transition circuit, with deterministic equal-prefix sharing. Its necessary deletions and tuple deletions alternate to one fixed point. Therefore every complete physical witness survives every deletion and every EMPTY is a sound impossibility result.

The packet-level result is a necessary relaxation. Different tuple supports can use different common words; generalized arc consistency does not join all those words into one whole-message action history. OPEN is neither physical SAT nor a decoded naming. The exactness claim covers the tuple relations and their finite reduced checks, not completeness of the packet relaxation. No language, copied-source assumption, crib or fitted letter map enters legality.

Coupling off executes the inherited native tier-B function verbatim. Its 122 historical synthetic price calls are replayed; the inherited Eye verdicts are referenced only through committed result metadata because this task prohibits even cached Eye packet access before the power gate.
