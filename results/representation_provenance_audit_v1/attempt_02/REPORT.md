# Attempt 02: carried phase with body-specific digit axes

**Disposition: redundant for the recorded small-codebook bound; no new screen proposed.** Source/ledger inspection only. No actual, raw, scratch, private, or ninth-message data was read; no script was run or imported.

## Candidate conjunction

Consider eight body streams of lengths `n_i`. Give each body its own fixed input-trigram digit permutation `π_i` (six choices), optionally its own whole-digit direction, and use one common fractionation period `T` and one initial global phase `r_0`. At the start of body `i`, the carried phase is

`r_i = (r_0 + sum(n_j for j < i)) mod T`.

Body boundaries truncate coordinate blocks, and the phase advances by the body payload length. This is the natural combination of the earlier common-axis carried-phase screen and the later body-local axis screen. The proposed marker-selected-axis variant is also a subset if a marker only selects one of the six fixed `π_i` and is then omitted.

## Exact inclusion in the existing per-body menu

The recorded leading-short-block menu independently scans every body over all six `π`, both directions, every period `B=1..n_i`, and every first-block width `q=0..B-1`. For any carried-phase body segment:

- If `T <= n_i`, set `B=T`. Set `q=0` when `r_i=0`; otherwise set `q=T-r_i`. The body's block widths are exactly the leading short block (if present), subsequent width-`T` blocks, and the truncated final block.
- If `T > n_i`, there is at most one internal cut in that body. If there is no cut, its decoded vector is the whole-body block, represented by `B=n_i,q=0`. If the first cut occurs after `q<n_i` tokens, the body is two blocks `[q,n_i-q]`, represented by `B=n_i` and that same `q` in the leading-short-block menu.

Each body-specific permutation and direction is already among that menu's independent choices. Therefore every decoded per-body vector in the carried-phase/body-specific-axis conjunction appears in its per-body superset. The menu does not need to preserve phase consistency between bodies to provide a necessary lower bound; allowing each body's `q` independently only enlarges the set.

Let `S_i` be a body’s decoded-triple support. Any shared injective codebook of size at most 30 requires `|S_i|<=30` for every body. The exact independent lower bound `max_i min_menu |S_i|` is therefore sufficient: the existing leading-short-block report gives minima `54, 56, 61, 53, 64, 62, 59, 61`; the maximum is 64. Hence this carried-phase/body-specific-axis conjunction cannot satisfy the same shared injective `<=30` codebook condition under the stated fractionation rules. This is a proof by containment in the existing finite scan, not a new actual-data exclusion or a proof about larger/noninjective codebooks.

The carried-phase common-axis result itself is narrower: it uses one common input permutation. The body-local aligned-boundary result scans all six per-body permutations but resets at body boundaries. The completed leading-short-block result is the relevant superset because it scans per-body permutations, directions, periods and leading phases. Its reported minimum is 64, which is already stronger than the `>30` criterion needed here. No `6^8` joint combination or boundary-vector search is warranted for this same support question.

## Evidence inspected

- `data/research-map.json`, node `leading-short-block-framing`: per-body permutation/direction/period/phase rule, completed 639,132-setting screen, and stated limit to short leading block.
- `notes/BREADTH_SCREEN.md`, “Leading short-block framing” (around lines 178–209): exact menu, phase meanings, all-eight per-body minima, and the 64-triple bound.
- `scripts/leading_block_framing_audit.py`: `PERMS` and `MENU`; `transformed_digits`, `decode_stream`, and `scan` (around lines 18–105) explicitly enumerate six permutations, both directions, all `B=1..n`, and all phases `q=0..B-1` independently for a body. Its `actual` routine was not called.
- `data/research-map.json`, node `joint-fractionation`: common input permutation with carried phase; 4,190,620 settings and the narrower common-axis scope.
- `data/research-map.json`, node `body-local-fractionation-small-codebook`: six per-body axes but aligned/reset boundaries; this is not by itself the covering menu.

**Conclusion.** Do not create a new source-only proposal/control artifact for this conjunction: the support test it would need is already covered by the more permissive leading-short-block menu. A genuinely different framing or a different codebook premise would need a separate prediction.
