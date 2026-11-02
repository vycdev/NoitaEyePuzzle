# Step949 profile terminology clarification

The frozen SPEC.md describes a zero legal-depth lower bound before the sixth
keyword coordinate is assigned, because the enumerator deliberately performs
no partial inference. The stored profile is the postorder result: for every
visited prefix, the componentwise longest legal depth over all its explicitly
enumerated complete-key extensions. This matches the definition in the sealed
C++ source. These are different moments of the traversal, not different tests.
No domain, input, decoder, acceptance rule or comparison was changed.

Native lazy-search histograms are not logical per-key depth profiles. The new
diagnostic adapter copies the frozen decoder and invokes it once per body with
a complete key, retaining each body's failure depth. This checks the physical
decoder's nine profiles independently of body-order early rejection. It does
not independently trace every lazy-search node. Complete-set comparisons test
the search shortcuts; the diagnostic supplies the extra zero-key depth check.
