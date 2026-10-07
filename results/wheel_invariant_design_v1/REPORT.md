# Wheel invariant design v1

## Duplicate check

The requested model is already open as `clocked-body-offset-wheel`. The translated-support bound in `results/clocked_rotor_peer_v1/DESIGN.md` explicitly requires a common reset and says it does not cover body phase offsets. `results/rotor_offset_bound_v1/REPORT.md` already derives the exact two-body relative-offset translated-support bound and its weak surrogate calibration. The finite pair-difference relaxation is closed as non-discriminating for Q size <=30 in `results/context_search_checkpoint_v1/ROTOR_REVIEW_RESULT.json`. Shared-coordinate modular cycle consistency is separately calibrated in `results/offset_rotor_coupling_corrected_v1/RESULT.json`, but it requires a candidate plaintext partition/ranks; it is not ciphertext-only. The two tested Kalevala editions are closed under their explicit source menus (map node `clocked-offset-kalevala-source`).

The bounded duplicate search of notes/*.md and scripts/*.py,*.cpp surfaced `notes/HOLD_ASSIGNMENT_PAIR_BOUND.md`, `notes/SCIENTIFIC_RESEARCH_DIRECTION.md`, `scripts/clocked_rotor_union.py`, `scripts/wheel_constraints.py`, and the wheel diagnostic scripts; nothing in this bounded search supplies an additional ciphertext-only whole-message offset invariant.

## Finding and falsifiable next hypothesis

I did not find a genuinely new ciphertext-only necessary condition that is both strong and finite under arbitrary independent body offsets. The key obstacle is that ciphertext alone does not identify which events share a plaintext state. The strongest retained shared-coordinate cycle test requires exactly that partition, while offset-invariant repeated-label pair differences lose all discrimination at Q<=30.

A plausible next hypothesis, not yet established as useful, is a joint eight-body translated-support lower bound: for each offset vector o in (Z/83)^8 (normalize o_0=0), form T_a(o)=union_b {-i-o_b mod83 : label a occurs at body position i}; then minimize |union_a (T_a(o)+x_a)| over distinct label coordinates x_a, using the selected observed-label menu. This is ciphertext-only and necessary because every element is x_a-q for some q in the shared codebook. Unlike the existing pair bound it couples all bodies to the same x_a and one global Q. It is falsifiable: a completed bound >30 excludes the model for that menu; a bound <=30 is only compatibility. Direct offset enumeration is 83^7, so a useful implementation needs a valid relaxation / branch bound first. No actual input or synthetic control was run, and no efficacy is claimed.

## Status

Redundancy finding plus one concrete open mathematical direction; no result is an Eye exclusion. No actual first-eight data, ninth body, raw data, or private fixture was opened or used.
