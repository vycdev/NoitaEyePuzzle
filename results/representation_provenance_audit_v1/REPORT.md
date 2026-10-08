# Representation provenance audit v1

**Scope.** This is a source audit only. It read `data/research-map.json`, root `README.md`, and the listed notes/scripts. It did not inspect the isolated input, raw transcription, ninth message, private fixture, scratch, or result payloads, and it ran no actual-data test.

## Finding

The allowed notes and code define the working symbol `n` as the canonical numeric value of a physical three-orientation trigram, then expand it directly as

`(n // 25, (n // 5) % 5, n % 5)`.

That is a base-five representation of the **supplied numeric value**, with leading zeroes preserved. The reviewed path contains no sorting of observed trigram tuples, dictionary lookup, or dense-rank remapping before this expansion. Thus the declared representation is direct base-five trigram values, not ranks assigned after observing 83 distinct tuples. For example, direct value 2 expands to `(0,0,2)`; a hypothetical dense-rank map of observed values `{0,2}` would instead map original 2 to rank 1 and expand to `(0,0,1)`. That distinction is substantive, but the latter mapping is not evidenced in the permitted producer code or notes.

This conclusion is narrower than a fresh end-to-end reconstruction. `scripts/aki_25cell_source_screen.py` names an input under `scratch/` and its `digits_of_value` function accepts an integer and expands it. Its caller already supplies numeric values; it does not reconstruct the physical eye sequence or derive `n` from raw geometry. `notes/METHODS.md` and `notes/TRIANGULAR_DECODER.md` identify the established physical triangular base-five reading and ordered symbols 0–82, while `notes/SOURCES.md` points to the original orientation/numeric transcription. Within the permitted sources, the upstream eye-order-to-integer transformation and the exact raw-record-to-snapshot mapping are source-referenced/asserted, not independently replayed here. Therefore no remapping mismatch is proven, and the report does not claim an end-to-end provenance proof.

The `research-map.json` representation route records expansion and marker uncertainty; its `physical-data` node explicitly warns that using canonical base-five values does not establish arithmetic modulo 5, 83, or 125. The base-five expansion is a representation convention, not evidence that the cipher itself performs base-five arithmetic.

## Ordering and orientation transforms

The default expansion preserves the three digit slots in their stated order. `notes/METHODS.md` calls the default the physical triangular base-five reading and distinguishes it from row-major eye strings and game-storage base 7. `notes/BREADTH_SCREEN.md` separately labels complete flattened-stream reversal and within-trigram digit-slot permutations as tested alternative hypotheses. Those transforms are not part of the direct expansion formula and should be recorded explicitly whenever used. The notes reviewed here do not give enough detail to reconstruct the raw physical traversal algorithm itself; the numeric-expansion code starts after that step.

The cited source notes and decision map report 83 distinct symbols/values in the observed domain 0–82. I did not recount the protected corpus, so this is a cited archived observation, not a new count. A contiguous range alone would not distinguish direct values from dense ranks; the distinction comes from the documented canonical-value convention and direct expansion code, not from cardinality 83.

## One concrete open representation variant

The decision map leaves the role of initial markers unresolved and says only specific conditional hold-swap header phase rules have failed (`initial-markers`, status `open`). A finite, different representation variant is:

> For each body, the leading marker `m` selects one cyclic permutation of the three orientation slots, with rotation `m mod 3`; the body is then expanded in that selected slot order. The marker is excluded from the body stream after selecting the order.

This fixes the mapping with no fitted per-body choice: one shared rule predicts the slot order for every body from its marker. A frozen follow-up should first verify exact encode/decode round trips on synthetic triples for all three marker residues, then on authorized data compare the predicted per-body slot orders against the canonical order and evaluate one predeclared whole-body consequence (for example, whether a previously specified shared source/codebook model gains complete-body witnesses under the marker-predicted orders). The prediction is that two bodies with markers congruent modulo 3 use the same slot rotation, and changing a marker by 1 modulo 3 cyclically shifts every body triple's digit slots. A free per-body permutation fit is not evidence for this rule. This is a proposed test only; no corpus test was run and no branch status is changed.

## Evidence read

- `data/research-map.json`: `representation` route (status open; canonical expansion and marker limit); `physical-data` (observed; explicit arithmetic caveat); `initial-markers` (open; scoped failed phase rules and unresolved general marker role).
- `notes/METHODS.md:4`: default physical triangular base-five reading versus row-major eye strings and game storage base 7.
- `notes/TRIANGULAR_DECODER.md:11-12,33-34`: declared ordered symbols 0–82 and numeric-to-orientation-digit invertibility.
- `notes/BREADTH_SCREEN.md:23-25,151`: canonical expansion and the distinction between complete-stream reversal and digit-slot permutations.
- `scripts/aki_25cell_source_screen.py:116-128`: bounds-check and direct expansion of `value`, then ordered iteration over the resulting orientations. The input path at line 23 is under `scratch/`; it was not opened.
- `notes/SCIENTIFIC_RESEARCH_DIRECTION.md:254-255,282-285`: recorded distinction between full 0–124 synthetic domain and observed first-eight 0–82 domain; this records domain scope, not a fresh reconstruction.
- `notes/SOURCES.md:8-10`: source attribution for original orientation JSON/numeric CSV and documented cross-check.

**Limitations.** No raw-eye geometry was reconstructed, no actual data was tested, no transformation mismatch was established, and the proposed marker rule remains an untested hypothesis. The notes' `data/README.md` citation is not treated as independently audited in this artifact.
