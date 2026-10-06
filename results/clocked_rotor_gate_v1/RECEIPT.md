# Phase-clocked rotor control receipt

The finite necessary constraint is `S_a + x(a) subset Q`, where `S_a`
contains the negative within-body positions of label `a`. For any three
distinct labels, minimizing the union of their translated residual sets over
distinct relative coordinates gives a ciphertext-only lower bound on
`|Q|`. The frozen selection rule takes the three largest residual sets and
breaks size ties by ascending label.

`controls.py` completed with 57,600 exhaustive modulus-five positive
instances. For each, all ten label triples matched an independent literal
enumeration of distinct coordinates. The deterministic modulus-83 plant had
83 observed labels and 744 total label-phase occurrences; its selected
triple was `(12,46,38)`, with lower bound 25 against planted `|Q|=27`. The
full per-label matching and planted-key checks also passed.

Reproduce with `python results/clocked_rotor_gate_v1/controls.py`.
Source SHA-256: `29a8ecf9117302fa4decba8c02c3169f5e6cc05a9d2e4360c301fd01118008e9`.
This is synthetic validation only. No actual ciphertext, numeric inputs,
private fixtures, corpora, ninth record, or closed YouTube source was read.
No complete key recovery was attempted, and no model exclusion or authorship
claim is made. An actual-data use would need the approved body snapshot and
the frozen top-three rule exactly as recorded in `DESIGN.md`.
