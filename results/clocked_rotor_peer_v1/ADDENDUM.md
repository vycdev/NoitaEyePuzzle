# Peer-run corrections and actual-derived audit

This addendum preserves `clocked_rotor_gate_v1` unchanged and corrects two
details in its earlier description. For three labels there are
`82*81 = 6,642` distinct nonzero relative-coordinate pairs modulo 83. For
four labels there are `82*81*80 = 531,360` ordered distinct nonzero shift
triples. The earlier `83*82` count was incorrect.

The earlier modulus-five comparison used equivalent union expressions and
should not be described as an independent oracle. The peer controls here
instead compare integer-bitset minimization against literal translated-set
unions for every full coordinate bijection in S5. They exhaust 32,768
ordered residual-set triples and 65,536 ordered quadruples with each set of
size at most two. Both widths also pass a positive 83-label plant.

The fresh peer actual-derived run pins its source, controls source, controls
result, and parsed expected input digest in its exclusive `actual/STARTED`
record before opening the first-eight snapshot. It independently extracted
all 83 residual sets and reproduced the root's selected labels and set
contents. The exact minima are 32 for labels `(13,64,26)` over 6,642
settings and 37 for `(13,64,26,60)` over 531,360 settings. Both completed
under the 55-second caps. These bounds exclude this exact shared reset
83-cycle/codebook model when `|Q| <= 30`; they do not recover a plaintext or
complete key. The scope is the authorized first eight bodies only, markers
omitted; no ninth input was read.

Fixed nonzero phase multipliers are absorbed by scaling wheel coordinates
and codebook residues by the inverse multiplier modulo 83. Body-specific
phase offsets are outside this common-Q model and are not covered by this
bound.
