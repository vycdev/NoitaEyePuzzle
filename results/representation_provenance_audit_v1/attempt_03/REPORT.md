# Attempt 03: correction for globally continuous fractionation

**Status: model distinction corrected; synthetic counterexample passes; actual-data bound not evaluated.** This attempt supersedes the containment claim in attempt 02 only for the global-concatenation interpretation. Attempt 02 is preserved. No actual, raw, scratch, private, or ninth-message data was read.

## Correction

Attempt 02 treated coordinate blocks as truncated at body boundaries. That is the existing `joint-fractionation` convention, but it is **not** the model proposed in the earlier addendum, which concatenated the body digit streams and then used one global block sequence. A global block may cross a body boundary. Its three recovered digits can then come from ciphertext tokens transformed by different per-body slot permutations. Such an output need not appear in either body’s independent leading-short-block vector. Consequently the existing leading-short-block per-body minima (including the reported 64 lower bound) do not prove an exclusion for this true cross-boundary model. The source-only proof in attempt 02 is valid only for body-truncated blocks and must not be applied to the global-concatenation variant.

## Exact synthetic counterexample

The standalone synthetic oracle in `synthetic_counterexample.py` uses two one-token bodies:

- Body A: value `1 = (0,0,1)`, identity slot order.
- Body B: value `25 = (1,0,0)`, slot order `(2,0,1)`, producing digits `(0,1,0)`.

With each body independently reset and block width 1, the decoded vector is `[1,5]`. Concatenating the transformed digit streams gives `[0,0,1,0,1,0]`. One global width-2 block has rows `[0,0]`, `[1,0]`, `[1,0]`, so its decoded vector is `[6,0]`. These vectors differ. The oracle also checks, for all 36 two-body axis pairs and all 6 `(period, first-block-width)` settings up to period 3, that the outputs from blocks fully contained in a body are a subset of the full global output. It passed all 216 synthetic cases. This validates the counterexample and subset accounting only.

## Necessary bound that is safe for global blocks

For fixed global period `B` and first-block width `q` (`q=0` means a full first block), let the global token-coordinate blocks be `[s_k,e_k)`. Let body `i` occupy `[a_i,b_i)` in the concatenated token stream and use fixed slot permutation `π_i`. Define `I_i(B,q,π_i)` as the set of decoded values from global blocks wholly contained in `[a_i,b_i)`. A block crossing any body boundary is omitted from this set.

Every value in `I_i` is still a decoded symbol in the full global transform. Therefore, for any shared codebook `K`,

`|K| >= max_i |I_i(B,q,π_i)|`.

This produces an efficiently computable necessary lower bound without enumerating `6^8` axis tuples:

`L(B,q) = max_i min_{π in S3} |I_i(B,q,π)|`.

The global axes may be coupled to markers, but the bound minimizes over every axis for each body, so the marker rule cannot make it invalid. A stronger fixed-setting bound is the minimum, over all axis tuples, of the union support `|∪_i I_i|`; this can use an exact 125-bit-set dynamic program with subset/superset dominance, but it is unnecessary for the first screen and has no computed result here.

The bound is safely conservative because it discards all boundary-crossing decoded symbols, including their possibly useful constraints. It can also be vacuous: with `B` equal to the entire concatenated length and no initial cut, the sole block crosses the body boundaries, every `I_i` is empty, and `L=0`. Any useful claim would need a frozen finite period/phase menu and must disclose settings with no interior blocks. No upper period bound or actual-data menu is selected in this attempt.

## Synthetic control and evidence

The control source is self-contained and imports no repository modules. Its 216 assertions establish only that global and body-reset decoding differ in the displayed case and that the defined interior outputs are a subset of the global outputs on the tiny cases.

Source/ledger scope checked before this correction:

- `data/research-map.json`, `joint-fractionation`: common slot permutation; global phase advances by payload length while boundaries truncate blocks. It is not the proposed per-body-axis cross-boundary rule.
- `data/research-map.json`, `body-local-fractionation-small-codebook`: all per-body permutations, but each body is separately reset; it is not the proposed global-block rule.
- `scripts/fractionation_gap_independent.py:44-49,103-145`: carried phase updates by body length, but each body’s interval masks are constructed separately, demonstrating the truncation convention.
- `scripts/leading_block_framing_audit.py:18-105`: all per-body axis, direction, period, and leading phase combinations, but `decode_stream` runs on a single body at a time.
- `notes/BREADTH_SCREEN.md`, “Leading short-block framing”: the archived 639,132 per-body settings and minima belong to that reset-per-body model, not to global blocks crossing boundaries.

**No actual corpus result, bound value, exclusion, or cipher claim is made.** Any next step must freeze an explicit finite `B,q` menu and decide whether marker-selected axes are part of the rule. The prior attempt’s 64 bound cannot be cited for this global-concatenation model.
