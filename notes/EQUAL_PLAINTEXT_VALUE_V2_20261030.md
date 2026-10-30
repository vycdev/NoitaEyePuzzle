# Equal-plaintext value v2 — step408, October30,2026

**PILOT_STOP. No readable text appeared or was sought.**

Started 2026-10-30T01:13:29Z; four-hour measured-awake cap. One active worker and numerical pools of one. Synthetic inputs only; no Eye input file was read, hashed or fitted. The only Eye context is the owner-supplied published scalars.

## Exact target and sampler

The plant law is uniform over all joint (legal key, free-source assignment) pairs satisfying the unchanged step391 framing, copied prefixes, immediate opening divergence, and equal-plaintext/unequal-ciphertext passages. Every initial deck permutation and every named legal identity/oriented-three-cycle action tuple has the same unconditioned weight. Free inputs are iid uniform before copies and conditioning. No source or key retries occur. A key with zero feasible sources has exactly zero weight. There is no catalogue restriction.

Deck label permutation cannot change ciphertext equality, so feasible-source counts depend on named actions but not the initial deck. The exact counter enumerates each body prefix as a deterministic deck/history automaton, joins the copied plaintext fields, and counts three unequal ciphertext-block constraints by exact marginal inclusion/exclusion. Remaining suffixes are unconstrained and contribute A^tail. It draws an action tuple in proportion to its integer count, an independent uniform deck permutation, then samples the first body, the second body conditional on it, and the third body conditional on both by their exact remaining counts; suffix symbols are iid uniform. This is backward sampling in an acyclic factor model.

The two edges with equal opening length at N4/N5 specify body0/body1 and body0/body2 divergence; body1/body2 are allowed to share further input. They do not require a ternary fork. Compatible prefix assignments and each actual input trie are checked against arity A. All bodies reset deck, history and previous output. The physical fallback guarantees no adjacent ciphertext doubles. Counts quotient only absent card names; named letters, all actions and observed-card positions are retained.

## Stage receipts

### Preparation

```json
{
  "counter_mismatch_detected": {
    "left_only": 1,
    "right_only": 0,
    "status": "COUNTER_MISMATCH"
  },
  "final_prose_route_rehearsed": true,
  "full_report_rebuilt": true,
  "genuine_UNSAT_empty": true,
  "infeasible_seed391999000_exact_count": 0,
  "pass": true,
  "physical_keys": 27000,
  "real_count_cap": true,
  "success_classes": [
    16,
    4
  ],
  "whole_s": 0.2879697500029579
}
```

### Sampler validation

```json
{
  "cells": [
    {
      "A": 2,
      "action_marginal_p": 0.920527418157158,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.9062167615259589,
      "draw_s": 0.06621191708836704,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 169156,
      "exact_joint_key_source_count": 259823616,
      "key_marginal_p": 0.5921389341916987,
      "key_test_groups": "full action tuple and full deck permutation",
      "keys_action_tuples": 25,
      "mode": "K0",
      "n": 4,
      "smallest_expected_key_bin": 10.08930612373588,
      "source_coordinate0_p": 0.1791091927267182,
      "tail": 6,
      "weights_and_brute_s": 0.030148042016662657,
      "zero_source_action_tuples": 0
    },
    {
      "A": 2,
      "action_marginal_p": 0.08618947865713676,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.6874919076617334,
      "draw_s": 0.06595412502065301,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 170875,
      "exact_joint_key_source_count": 262464000,
      "key_marginal_p": 0.48221347943947085,
      "key_test_groups": "full action tuple and full deck permutation",
      "keys_action_tuples": 25,
      "mode": "LF4",
      "n": 4,
      "smallest_expected_key_bin": 21.906851987320167,
      "source_coordinate0_p": 0.2600112880642231,
      "tail": 6,
      "weights_and_brute_s": 0.029899165965616703,
      "zero_source_action_tuples": 0
    },
    {
      "A": 3,
      "action_marginal_p": 0.011737717626144055,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.056320385912440575,
      "draw_s": 0.06617224996443838,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 96126702,
      "exact_joint_key_source_count": 1681832778192,
      "key_marginal_p": 0.022512918013829257,
      "key_test_groups": "full action tuple and full deck permutation",
      "keys_action_tuples": 12,
      "mode": "K0",
      "n": 4,
      "smallest_expected_key_bin": 67.41992459077603,
      "source_coordinate0_p": 0.6735789948215019,
      "tail": 6,
      "weights_and_brute_s": 0.3880017919000238,
      "zero_source_action_tuples": 0
    },
    {
      "A": 3,
      "action_marginal_p": 0.9573220969800581,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.6959186574610456,
      "draw_s": 0.0654691249364987,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 98203139,
      "exact_joint_key_source_count": 1718162119944,
      "key_marginal_p": 0.8874242387376037,
      "key_test_groups": "full action tuple and full deck permutation",
      "keys_action_tuples": 12,
      "mode": "LF4",
      "n": 4,
      "smallest_expected_key_bin": 67.29200207473342,
      "source_coordinate0_p": 0.7900574801897282,
      "tail": 6,
      "weights_and_brute_s": 0.46356312499847263,
      "zero_source_action_tuples": 0
    },
    {
      "A": 2,
      "action_marginal_p": 0.640249121114564,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.17656681639328503,
      "draw_s": 0.0654581249691546,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 7561616,
      "exact_joint_key_source_count": 116146421760,
      "key_marginal_p": 0.14007263255745914,
      "key_test_groups": "full action tuple and first deck card; full deck marginal tested separately",
      "keys_action_tuples": 225,
      "mode": "K0",
      "n": 5,
      "smallest_expected_key_bin": 6.098167375862515,
      "source_coordinate0_p": 0.8652416481800799,
      "tail": 7,
      "weights_and_brute_s": 0.29877999995369464,
      "zero_source_action_tuples": 3
    },
    {
      "A": 2,
      "action_marginal_p": 0.03403328966207524,
      "all_feasible_reencrypt": true,
      "brute_count_mismatches": 0,
      "deck_marginal_p": 0.8166383798731934,
      "draw_s": 0.06553691602312028,
      "draws": 20000,
      "exact_conditioned_prefix_pairs": 7632271,
      "exact_joint_key_source_count": 117231682560,
      "key_marginal_p": 0.2869979725157168,
      "key_test_groups": "full action tuple and first deck card; full deck marginal tested separately",
      "keys_action_tuples": 225,
      "mode": "LF4",
      "n": 5,
      "smallest_expected_key_bin": 8.996011803040012,
      "source_coordinate0_p": 0.7243411753689807,
      "tail": 7,
      "weights_and_brute_s": 0.37680437497328967,
      "zero_source_action_tuples": 0
    }
  ],
  "pass": true,
  "whole_s": 16.637008833000436
}
```

### Nested-count rehearsal

```json
{
  "cells": [
    {
      "A": 2,
      "C0_bits": [
        0.0,
        1.0,
        0.0
      ],
      "C0_counts": [
        1,
        2,
        1
      ],
      "censor_rate": 0.0,
      "last_true_counts": [
        1,
        2,
        1
      ],
      "mean_bits_per_equality": 0.0,
      "mean_shared_opening_gain": 0.0,
      "n": 5,
      "plants": 3,
      "reader": "K0"
    },
    {
      "A": 2,
      "C0_bits": [
        0.0,
        1.0,
        0.0
      ],
      "C0_counts": [
        1,
        2,
        1
      ],
      "censor_rate": 0.0,
      "last_true_counts": [
        1,
        2,
        1
      ],
      "mean_bits_per_equality": 0.0,
      "mean_shared_opening_gain": 0.0,
      "n": 5,
      "plants": 3,
      "reader": "LF4"
    },
    {
      "A": 2,
      "C0_bits": [
        0.0,
        0.0,
        2.0
      ],
      "C0_counts": [
        1,
        1,
        4
      ],
      "censor_rate": 0.0,
      "last_true_counts": [
        1,
        1,
        4
      ],
      "mean_bits_per_equality": 0.0,
      "mean_shared_opening_gain": 0.0,
      "n": 6,
      "plants": 3,
      "reader": "K0"
    },
    {
      "A": 2,
      "C0_bits": [
        0.0,
        6.321928094887363,
        0.0
      ],
      "C0_counts": [
        1,
        80,
        1
      ],
      "censor_rate": 0.0,
      "last_true_counts": [
        1,
        4,
        1
      ],
      "mean_bits_per_equality": 0.24010711638263127,
      "mean_shared_opening_gain": 0.0,
      "n": 6,
      "plants": 3,
      "reader": "LF4"
    }
  ],
  "exact_set_comparisons": 132,
  "false_exclude_plant": true,
  "fibres": 12,
  "physical_keys": 4866480,
  "set_differences": 0,
  "true_nested_contain_plant": true
}
```

### Power pilot and forecast

```json
{
  "available_s": 12256.091144,
  "calibration": [
    {
      "expected_n8_bootstrap95": [
        0.03302005209835742,
        0.23114036468850194
      ],
      "half_width": 0.09906015629507225,
      "mode": "K0",
      "pilot_bits_per_equality": [
        0.26416041678685936,
        0.0
      ]
    },
    {
      "expected_n8_bootstrap95": [
        0.27951386666532196,
        0.3716345659360978
      ],
      "half_width": 0.04606034963538791,
      "mode": "LF4",
      "pilot_bits_per_equality": [
        0.3869880158145604,
        0.26416041678685936
      ]
    }
  ],
  "counter_forecast_before_2x": 818.283903747797,
  "counter_s": [
    0.7418779999716207,
    2.130947666009888,
    1.4430607079993933,
    1.26768120797351
  ],
  "draw_forecast_before_2x": 1.4656007945905596,
  "forecast_s_at_2x": 12520.59610496888,
  "max_half_width": 0.09906015629507225,
  "positive_control_detected": true,
  "positive_control_exact_bits": 2,
  "sampler_s": {
    "K0": 114.17699404200539,
    "LF4": 122.95939437602647
  },
  "source_forecast_before_2x": 5440.548547942052
}
```

### Main cells

```json
{
  "Eye_bit_range": null,
  "c_fit": null,
  "fresh_main_plants": 0,
  "law_verdict": null,
  "planned_plants": 96,
  "status": "NOT_RUN"
}
```

## Interpretation and preservation

The power criterion passed: expected eight-plant bootstrap half-widths are 0.099060156 (K0) and 0.046060350 (LF4) bits per equality, below .25. These estimates use only two pilot plants per reader and are unstable population-precision estimates. The exposed hand fixture independently detects the exact 16→4 class drop (2 bits), so zero gains in other controls do not indicate an insensitive counter.

The unchanged operation proxy and conservative four-times pilot fibre-cost allowance, followed by the required two-times safety factor, forecast **12520.596 seconds (3.478 hours)** for the 96-plant main. The decision had 12256.091 seconds available after the predeclared 900-second delivery reserve: a 264.505-second shortfall. Raw global time remaining was 13156.091 seconds; the stop is specifically a conservative planning-budget stop, not a proof that faster execution is impossible. The total forecast including elapsed work and delivery is 4.073 hours. The N5/N6-only 64-plant design would forecast 1099.644 seconds, but was not substituted after the pilot.

The original provisional forecast accidentally charged an all-key build to each selected-key draw and retained an inherited 90-minute main cap. The cap correction was recorded while the LF4 source count was still running, before calibration or any main data. The dimensional error was corrected during receipt checking, preserving the original receipt and original driver. The corrected selected-key draw term is 1.465601 seconds before the two-times safety factor. Neither correction changes plants, counts, bootstrap values, the .25 power threshold, the operation proxy, the conservative fibre multiplier or the delivery reserve. Both the provisional and corrected planning calculations stop the main. These are transparent planning corrections, not a regraded scaling-law test.

|Stage|N/A|Reader|Plants|C0 classes|Final true classes|Mean bits/equality|Shared-opening gain|Censor rate|
|---|---|---|---:|---|---|---:|---:|---:|
|Development rehearsal|5/2|K0|3|[1, 2, 1]|[1, 2, 1]|0.000000000|0.0|0.0%|
|Development rehearsal|5/2|LF4|3|[1, 2, 1]|[1, 2, 1]|0.000000000|0.0|0.0%|
|Development rehearsal|6/2|K0|3|[1, 1, 4]|[1, 1, 4]|0.000000000|0.0|0.0%|
|Development rehearsal|6/2|LF4|3|[1, 80, 1]|[1, 4, 1]|0.240107116|0.0|0.0%|
|Excluded power pilot|6/3|K0|2|[18, 3]|[6, 3]|0.132080208|0.0|0.0%|
|Excluded power pilot|6/3|LF4|2|[5, 3]|[1, 1]|0.325574216|0.0|0.0%|

All table rows are development or excluded pilot results. **Every requested main cell (N5/N6/N7 × A2/A3, both readers, eight plants each) is NOT RUN.** No main C0 means, eight-plant confidence intervals or censor estimates are claimed. A4's additional conservative forecast is about 1984.0 hours and it was not included. No main law freeze, c fit, held-out A3/A4 prediction or Eye equality-bit placement occurred. The code's unexecuted law function is not a preregistered main result.

Exact sampler validation factorizes only proved free-suffix and initial-deck multiplicities. The brute-force prefix traversal does not claim to have individually visited trillions of full joint pairs. [Sampler proof and validation details](../results/equal_plaintext_value_v2_20261030/SAMPLER_THEORY.md) state the formula, fork interpretation, arithmetic bounds, grouped key tests and independence limits. Initial development used a full-word automaton replay; its optimized prefix traversal reproduces all six integer weight files exactly. Source draws were replayed deterministically, not resampled to improve p values. False controls use unequal symbols from all cross-body positions and add no source-conditioning restriction.

Three pending administrative handoffs (349,384,404) were folded into the ledger with hashes and their qualifications retained; only their administrative rows were read for the two excluded steps. Eleven additional administrative handoffs (377,394,395,406,407,409,411,412,413,417,419) arrived on rebase and were folded with their qualifications and hashes preserved. For excluded steps377/394/406 only those administrative handoffs were read. Their live research paths were not opened. Stage clocks and source pins are in CLOCK.jsonl/SCOPE.json; budget amendment and correction receipts preserve every planning version. No AGENTS Completed section was added.

The bits are reductions in finite joint support, not source entropy or recovered key bits. False cribs that empty a fibre have infinite count ratios. Capped counts are lower bounds and never become exact bits or empty-set evidence. The copied CNF/blocker shares historical encoding dependencies; independent physical enumeration supplies the separate small finite oracle, not an independently checked SAT proof certificate. No recovery gate, cipher SIGNAL, family-weight or Tier2 credit follows.

No Eye bit range is computed unless the final verdict is CRIB_LAW_ACCEPTED or CRIB_VALUE_NEGLIGIBLE. Extrapolating from N ≤ 7 would not be a proof. The owner recovery gate remains 98% plus proven ciphertext equivalence. Historical sources and receipts remain unchanged. No private fixture, prohibited live research paths, game/save/login, external contact/post, system or power setting, event logs, unrelated processes or other-clone write was used.

Compact receipts and source are in [results](../results/equal_plaintext_value_v2_20261030/); ignored bulk files are pinned in GENERATED_MANIFEST.json. Regeneration is in REPRODUCE.md.

NEXT: Precompute and authenticate the exact N7/A2–A3 source-weight tables so the calibrated main fits a fresh four-hour budget.
