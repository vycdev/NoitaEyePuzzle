# Adjacent-plaintext sum with a period-four key and collision bump

The forward numeric Eye bodies cannot satisfy the following model with a common nonzero scale and plaintext rank codes in `0..38`:

```text
raw_i = a * (p_i + p_(i-1)) + k_(i mod 4)    (mod 83)
c_i   = raw_i + [raw_i == c_(i-1)]           (mod 83)
```

This result does not require repeated motifs to encode equal plaintext. It permits arbitrary independent initial plaintext/cipher states, keeps the first visible marker separate, and uses the original forward body coordinates. It does not exclude arbitrary 83-code syllable alphabets, unknown nonlinear codebooks, other collision rules or other traversals, and supplies no plaintext or key.

The concrete operation comes from GarethLowe's primary research notebook, the 2026-08-10 H6 entry on [branch `claude/bootstrap-files-extract-myxfgl`](https://github.com/GarethLowe/Noita-Eyes/blob/claude/bootstrap-files-extract-myxfgl/NOTEBOOK.md). The notebook's tested variant has scale one and uses Finnish syllable codes over Z83. Its statistical claims are not adopted here. The independently implemented finite test concerns the small consecutive-code version of that operation, enlarged to all 82 nonzero scales.

October 9 decoder qualification: the [full-alphabet inverse analysis](COLLISION_BUMP_AMBIGUITY.md)
shows that the source's scale-one repair has exactly 2^J preimages per fixed key,
where J counts successive +1 transitions. Thus the still-generatable 83-code
version is not a uniquely reversible cipher on unrestricted unit strings.
This does not alter the small-codebook exclusions below or exclude a model
with separately specified source restrictions or extra terminal information.

## Sound relaxation and signed integration

Let `sign_i = (-1)^i`, `s = a^-1 mod 83`, and `r_i = sum_(j<=i) sign_j*c_j`. Write the collision correction as `epsilon_i in {0,1}`, so the raw value is `c_i-epsilon_i`. For `i>=1`, a correction can occur only when `c_i=c_(i-1)+1 mod 83`. Let `E_i` be the signed correction sum over positions `1..i`. Every correction path is included in the independently relaxed prefix interval

```text
e_i = -E_i in [-number_of_even_opportunities, +number_of_odd_opportunities].
```

The sign is essential: the interval for `E_i` has the opposite endpoints. The first correction is absorbed into the unrestricted message shift. The actual encoding equation therefore implies

```text
s*(r_(m,i)+e_(m,i)) - sign_i*p_(m,i) = b_m + F_i       (mod 83),
b_m = initial_plain_m + s*epsilon_(m,0),
F_i = s*sum_(j<=i) sign_j*k_(j mod4).
```

The probe permits **any common `F_i` at every position**, rather than only a period-four alternating integral. It also lets each position choose its prefix correction independently, without requiring a consistent correction path. These changes enlarge the model. An exclusion of this relaxation is consequently an exclusion of the stated period-four rule.

For width `K`, the finite allowed-center set is

```text
C_(m,i) = {s*(r_(m,i)+e)-sign_i*p : 0<=p<K, e_min<=e<=e_max}.
```

If two messages share position `i`, their fixed difference `b_b-b_a` must belong to `C_(b,i)-C_(a,i)`. The default artifact contains one empty intersection certificate for **every scale**, separately at `K27` and `K39`. Each certificate lists its original body positions, the two prefix records and all allowed differences. An independent ordinary-set implementation reconstructs the sets and verifies that their intersection is empty. No search limit enters those 164 certificates. Monotonicity of the allowed sets gives exclusion for every width at most 39.

The script also implements a complete finite message-shift CSP for cases without an empty pair intersection. It fixes one shift per connected component to zero as an additive gauge, propagates exact binary supports and the common-center intersection of assigned shifts, then explicitly checks all messages at each position at a complete assignment. A node limit returns `unknown_node_limit`; it never returns an exclusion for a capped branch. Passing this relaxation is only necessary feasibility and is not decoding.

## Data and controls

All nine bodies contribute their actual lengths, totaling 1027 outputs. Body positions are zero-based after removing the first visible marker. The ten subsequent collision opportunities are:

| Message | Body positions |
|---|---|
| east1 |86|
| west1 |33|
| east2 |none|
| west2 |none|
| east3 |97|
| west3 |25,60|
| east4 |39,54|
| west4 |51|
| east5 |39,55|

Four actual period-four collision encodings use all nine lengths, rank width 27, scales 1, 2, 12, 82, random common keys and independent initial states. Every third message forces a first-symbol collision to exercise the absorbed initial correction. They contain 13, 10, 25, 29 corrections respectively. Their true prefix centers satisfy the relaxation, and the finite unknown-shift solver finds a feasible witness in all four cases; 4108 source-encoded outputs are checked.

Small moduli 5 and 7 provide 154 explicitly enumerated correction paths and 1680 independent signed-center comparisons. An additional 240 small three-message CSP instances compare the finite solver with exhaustive ordinary-set enumeration of every pair of free message shifts: 92 are feasible and 148 infeasible. Feasible solver witnesses are checked against the independently constructed sets.

## Reproduction and limitations

```powershell
python scripts/collision_period_probe.py
```

This regenerates `results/collision_period_probe.json` deterministically in UTF-8 with LF newlines. SHA-256:

```text
6f10c4b5617ce36f6ab16d957ee4f8df951805c1ff91c212b27ce857519eeefe
```

An optional `--minimum --output <separate-path>` sweeps larger consecutive-code widths until its first feasible or unresolved width. An exploratory run completed finite exclusions at widths 40 through 46 before it was stopped during a later width, but it did not persist those trial objects. Those larger results are not archived proof, are not needed for the reproduced width 39 exclusion and establish no exact minimum. No Eye plaintext, recovered source key or reencryption claim results from this probe.
