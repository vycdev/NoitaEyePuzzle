# Common-zero graph constraint for plaintext differences

The first-eight result is `NECESSARY_NONEMPTY_FIXED_MODEL`. An independent
checker rebuilt the graph from the selected input and verified all 83 zero
hypotheses and the saved necessary witness. This supplies neither a complete
inverse table nor a plaintext word. The Eye Messages remain unsolved.

## Conditional model

The model is one common function of consecutive plaintext-rank differences,
modulo 83, with rank book `Q={0,33,...,58}`. Each message has an unrestricted
preceding memory seed. Its first output contributes no graph edge. The actual
stage freshly derives full interior label support, making the common function
a permutation under these premises. The test covers eight bodies, 914 rank
positions, 906 interior outputs and 898 consecutive interior-output pairs.
It does not join messages or wrap their ends.

Fourteen increments have a rigid form. An increment in `26..32` can only end
at rank 0; one in `51..57` can only start at rank 0. Their fourteen distinct
output labels exclude the output label for increment zero. Each has at most
27 incoming and outgoing neighbors and no self-loop. Any bidirected neighbor
must be either the zero label or its opposite-increment partner.

For each proposed zero label, the filter forms the set satisfying these local
conditions. It then removes a label whose nonzero bidirected partner is outside
that initial set. Every valid fourteen-label selection must survive this
simultaneous pass. If fewer than fourteen labels survive for every proposed
zero, the conditional model is excluded. Otherwise the surviving set provides
only a necessary graph witness. The independent checker uses ordinary sets
and checks both the complete predicate and the canonical saved witness.

## Validation and evidence

Seven fixed abstract graph controls passed independent checking: four on a
seven-vertex graph and three on 83 vertices. The four small cases also passed
420 literal candidate checks. Controls cover positives, degree failures,
bidirected branching and partner-closure failures. They test this predicate;
they do not plant or recover an Eye plaintext.

The producer ran once, and the independent check ran once. The full saved
record is [the result certificate](../results/plaintext_difference_rigid14_actual_certificate.json).
It preserves graph rows, all zero-hypothesis records, the witness, the independent
audit, input scope and source bindings. The actual ninth message was not
numerically decoded. Complete model compatibility was not established.

The checkpoint archive preserves the calibration and actual stages without
rerunning them. Its portable integrity command checks bytes, UTF-8 and Python
syntax only:

```powershell
python scripts/plaintext_difference_rigid14_checkpoint_archive.py
```

The next proposed strengthening is [complete AllDifferent matching and
conditional wholebody path support](PLAINTEXT_DIFFERENCE_MATCHING_PATHS.md).
These rules constrain one shared inverse
table more strongly than singleton propagation or this graph relaxation.
They need their own controls and independent proof contract before use.
