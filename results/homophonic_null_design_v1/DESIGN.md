# Exact one-null homophone model: calibration design

This is an empirical model, not a historical attribution. A single global label q emits the empty string at every occurrence; each other label emits one fixed Unicode character shared across all bodies. Distinct labels may share characters. No other operation is allowed.

For a candidate q and body, delete every q occurrence. A source-window match requires equal lengths and a consistent label-to-character assignment at every remaining position. Across bodies, assignments must agree. A candidate q must occur in the ciphertext union, every projected body must be nonempty, and at least two distinct decoded characters must appear (degeneracy guard). No free deletion positions are introduced.

Frozen controls use two planted tiny bodies and one source, plus two-null, shared-key conflict and one-character degeneracy negatives. A direct positional oracle checks the optimized projected-label matcher across 250 fixed-seed tiny random cases. Because alternative source windows may fit, q is considered recovered only if its label is unique across all exact witnesses; the positive deliberately records any ambiguity rather than selecting a preferred window. Synthetic success tests implementation capability only. No actual ciphertext or corpus source scan is authorized here.

## Prior-scope distinction

`HOMOPHONIC_LANGUAGE_SEARCH.md` explicitly excludes nulls; its model requires each label to emit a character. The COPY branch also emits one character at every input position, with one contextual repeated-character operator. A stationary null label changes output length and is materially distinct. `HOMOPHONIC_LETTERS_LANGUAGE_SEARCH.md` tests a shared COPY symbol and letter-only normalization, not an empty-output label. The precise source search is not a test of whether Eye messages use this model.