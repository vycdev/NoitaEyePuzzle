# W019 — Bound strict cyclic pools after warm-up (Codex worker, GPT-6.2 Sol, 2026-12-03 08:30:25–08:38:08 UTC)

## Result

The nine Eye suffixes after body offset 24 contain 47 mutually incompatible glyphs.
Independent coordinate replay verified all 1,081 edges, including the 465 edges required for the planned 31-glyph certificate.
Every edge persists when the suffix starts earlier, so the strict cyclic model needs at least 47 disjoint pools for every common cutoff from 0 through 24.
The exact pool minimum, the actual encoding mechanism and the plaintext remain unknown.

## Test as fixed before running

Frozen at 2026-12-03 08:32:17 UTC. Use the `message`, `index`, and `value` columns of `data/derived/trigrams.csv` in canonical E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Body offset 0 is CSV index 1. Test only body offsets `[24, end)` (CSV `[25, end)`) across all nine bodies. The allowed cutoff is a common integer 0 through 24 inclusive. Verify the input and witness coordinates independently against `data/derived/messages.json`. These are the only corpus inputs.

Input-layout correction at 2026-12-03 08:35:54 UTC, before graph construction. The original freeze prose and a validation assertion placed glyph 66 at index 0. Index 0 is the panel-specific marker and index 1 holds the common glyph 66. The first loader attempt stopped at that assertion. The frozen body start, cutoff, graph and grading rule stayed as specified.

The model partitions the 83 labels into at most 30 disjoint pools shared across bodies. After the cutoff, each activation of a pool emits and advances by one step in its fixed cyclic order. Interleaving and starting phases are arbitrary. A same-pool pair must alternate when all other labels are erased. For each of the 3,403 unordered pairs, add an incompatibility edge if both labels appear in a single tested suffix and two consecutive occurrences in that pair projection have the same label. Record the first qualifying body and projected repetition in canonical order, with the other label's first suffix occurrence. Keep bodies separate. Each such witness remains valid when extending the suffix left, so the cutoff-24 graph is sufficient for all 25 cutoffs.

Sort vertices by decreasing graph degree, breaking ties by increasing label. Run one greedy clique start per vertex in that order, then use the lexicographically first of the longest sorted cliques. If it has fewer than 31 vertices, run exact target-clique branch-and-bound with a greedy coloring upper bound and a cap of 1,200 process CPU seconds. If a clique is found, take its first 31 sorted labels as the primary certificate and independently verify all 465 edges by coordinates. Any larger greedy clique is an additional lower bound only if all its edges are independently verified. An independently verified 31-clique gives SIGNAL and refutes the stated family for every allowed cutoff. A completed search with no 31-clique gives NOTHING and bounds the maximum clique by 30. A valid greedy coloring of at most 30 colors passes only this pairwise screen. A capped search without a certificate is UNKNOWN (UNCLEAR). A control or verifier failure blocks grading.

Run controls before reading the Eye input. Use three nine-body round-robin plants with the canonical body lengths `98,102,117,101,136,123,118,119,113`, 83 labels and 27, 29 or 30 pools (seeds 19027, 19029, 19030). Shuffle the label order once per plant, divide into balanced pool sizes with larger pools first, and use that cyclic order everywhere with independent starting phases. Interleave via repeated shuffled passes over pool IDs. Put `A,X,A,B` at the start of the first warm-up for a true pair A,B and an outside label X. Require this edge at cutoff 0, all true pairs compatible at cutoff 24, and complete label coverage after the cutoff. Make one matched no-double shuffle of each plant, keeping the prefix and each suffix's histogram, using seeds 19127, 19129, 19130 and up to 10,000 rejection draws per suffix. Report their bounds descriptively with no statistical threshold. A separate hand-built cycle at cutoff 24 has suffix `[0,2,1,2,0,2,1,2,0]`. Replace its first 1 with a 3 to break pair (0,1) and require the specific witness at body offsets 24 and 28, with 1 at 30. Check that the repeat in `[0,2,0]` does not count against label 1 even if 1 occurs in another body. Check exact search on every four-vertex graph at thresholds 2–4 against brute force and check the cap path with zero budget.

The earlier 78-pool certificate used 914 events from the first eight full bodies and did not impose the both-present guard within each body. Its witnesses may fall in the omitted warm-up. The checker identified this exact suffix screen as untested. W019 reuses the established projected-witness routine on suffixes with both labels present. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [Earlier certificate](../HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound) · [Gathered proposal](../gather/GATHER_2158.md#ideas) · [Checker](../check/CHECK_2158.md#ideas)

## What was run

From the repository root, ran these commands with Python 3.9.6. Controls completed in 2.818 seconds, the Eye screen in 0.118 seconds, and independent verification in 0.048 seconds. The successful run spanned 08:36:25–08:36:29 UTC. [Screen](../../scripts/work/W019/screen.py) · [Independent verifier](../../scripts/work/W019/verify.py)

```sh
python3 -B scripts/work/W019/screen.py controls
python3 -B scripts/work/W019/screen.py eye
python3 -B scripts/work/W019/verify.py
```

The screen evaluated one suffix graph covering nine bodies, 811 suffix glyphs, and all 3,403 unordered label pairs. The 83 deterministic greedy starts yielded a clique beyond the target, so the 1,200 CPU-second exact fallback was unnecessary on the Eye input. The first synthetic control receipt precedes the loader assertion correction. The same controls passed again on the final script. [Initial controls](../../results/work/W019/controls_pre_layout_fix.json) · [Final controls](../../results/work/W019/controls.json)

## Results

The Eye graph had 3,088 incompatible pairs and 315 pairs with no qualifying conflict. The suffix lengths were 74, 78, 93, 77, 112, 99, 94, 95 and 89 in canonical order. The first 31 glyphs below form the primary certificate. The independent verifier matched all 1,027 body values by digest, reconstructed the 3,403 pair classifications using position lists, and replayed every saved clique coordinate against the JSON trigram values. [Eye graph and certificates](../../results/work/W019/eye.json) · [Independent verification](../../results/work/W019/verification.json)

```text
0 5 6 9 11 13 14 17 18 19 20 21 22 23 25 26 30 34 37 40 41 43 44 45 46 47 48 49 51 54 57
60 62 63 64 65 66 67 71 72 73 75 77 78 79 80 81
```

For example, the E1 witness for `(0,5)` has glyph 5 at body offsets 51 and 64 (CSV indices 52 and 65), with neither 0 nor 5 between. Glyph 0 appears at body offset 31 (CSV index 32) in the same suffix. The primary certificate has witnesses from all nine bodies. In canonical order the counts are 150, 136, 115, 13, 23, 18, 4, 3 and 3.

| True pools | True within-pool pairs checked | Plant incompatible edges | Plant greedy clique | Matched shuffle incompatible edges | Matched shuffle greedy clique |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 27 | 87 | 764 | 9 | 2,658 | 32 |
| 29 | 79 | 985 | 10 | 2,186 | 24 |
| 30 | 76 | 1,081 | 11 | 2,016 | 25 |

All 242 true within-pool pairs passed at cutoff 24. Each plant's deliberately conflicting warm-up pair produced an edge at cutoff 0. The broken pool gave the expected offsets 24, 28 and 30, and the separated-partner control produced no edge. The exact fallback agreed with brute force on all 192 small graph and target combinations and returned capped at zero budget. The three matched shuffles are descriptive controls. The Eye contradiction follows from its coordinates without a statistical threshold.

## Limits

The lower bound applies to shared disjoint membership and uninterrupted one-step cycling from a common body cutoff in `[0,24]`. It allows arbitrary interleaving and starting phases, and still applies if each body chooses its own fixed order within the shared pools. Later cutoffs, skipped advances, internal resets, and changing or overlapping pools remain outside the tested family. The search constructed a lower bound of 47 on the required pools. The maximum clique and minimum feasible pool count remain unmeasured. This screen evaluated glyph sequences, with no candidate plaintext to grade.

## Next

For a model that motivates a longer warm-up, bracket the last cutoff with a verified 31-clique and the first cutoff with a verified 30-coloring. Budget 30 CPU minutes and treat a cap as UNKNOWN. A coloring would pass the pairwise condition only.

WORK_SUMMARY id=W019 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=8
