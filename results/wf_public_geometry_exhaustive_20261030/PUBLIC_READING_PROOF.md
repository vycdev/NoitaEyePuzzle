# Public digit-convention audit, without target access

The published repository rule is in `data/README.md`, lines43–46: upward
and downward triangles use the stated upper/lower row coordinates, followed
by the numerical reading `25*a + 5*b + c`. That documentation was inspected;
no raw row, derived Eye array, label receipt or target hash file was opened.
The later run uses the already derived repository `messages[name].values`
arrays and excludes metadata c0 as specified by the task.

The frozen machine's public alphabet is the entire integer domain0..82.
This mathematical domain is independent of which labels a target happens to
contain. Represent each integer by exactly three base5 digits, retaining
leading zeros. The marginal digit counts over these83 possibilities are:

|Position|Digit0|Digit1|Digit2|Digit3|Digit4|
|---|---:|---:|---:|---:|---:|
|first|25|25|25|8|0|
|second|20|18|15|15|15|
|third|17|17|17|16|16|

A position permutation followed by one global permutation of the five digit
names is a bijection on all125 base5 triples. If it maps every domain label
back into0..82, its83 images equal that same set. The three marginal count
multisets differ, so positions must remain fixed. The first marginal forces
digits3 and4 fixed. The second forces0 and1 fixed; then2 is fixed as well.
Therefore **identity is the sole admissible convention** under this exact
whole-alphabet rule. The independent720-row enumeration in
DIGIT_CONVENTIONS.json agrees.

This is a domain proof, not a scan of observed Eye labels. It introduces no
rank compression, offset normalization, observed-subset selection or
position-dependent digit codebooks. It does not reconstruct a new raw-glyph
transcription. The primary reading is affine-equivalent to itself; more
generally a legal face map `u*c+v mod83` is absorbed by the affine deck as
`alpha'=u*alpha` and `beta'=u*beta+v`, modulo83. No extra run is credited for
an affine relabelling.
