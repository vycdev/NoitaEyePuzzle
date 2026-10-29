# Step 361 synthetic LF4/K0 paired census

Groups: 8. K0/LF4 S2: 628/274; gap 354. Eligibility term: 0.

Common-grid patterns: {'neither': 8348, 'K0_only': 594, 'LF4_only': 240, 'both': 34}. Divergence-window mismatches: 0.

| Provenance | K0-only loss | LF4-only gain | eligibility | net | mean | signed share (only if gap positive) |
|---|---:|---:|---:|---:|---:|---:|
| background | 560 | 217 | 0 | 343 | 42.875 | 0.9689265536723164 |
| copied_aligned | 0 | 0 | 0 | 0 | 0.0 | 0.0 |
| copied_misaligned | 0 | 1 | 0 | -1 | -0.125 | -0.002824858757062147 |
| one_copied | 34 | 22 | 0 | 12 | 1.5 | 0.03389830508474576 |

## Cohorts

| Cohort | Groups | K0 / LF4 | K0 / LF4 median | gap median [min,max] | positive / zero / negative |
|---|---:|---:|---:|---:|---:|
| all | 8 | 628 / 274 | 69.5 / 34.0 | 44.5 [18, 90] | 8 / 0 / 0 |
| language:en | 4 | 282 / 138 | 69.5 / 32.5 | 37.5 [18, 51] | 4 / 0 / 0 |
| book:5186 | 2 | 129 / 62 | 64.5 / 31.0 | 33.5 [18, 49] | 2 / 0 / 0 |
| language:fi | 4 | 346 / 136 | 78.5 / 34.0 | 44.5 [31, 90] | 4 / 0 / 0 |
| book:11940 | 1 | 92 / 43 | 92 / 43 | 49 [49, 49] | 1 / 0 / 0 |
| book:13691 | 1 | 125 / 35 | 125 / 35 | 90 [90, 90] | 1 / 0 / 0 |
| book:13920 | 1 | 64 / 33 | 64 / 33 | 31 [31, 31] | 1 / 0 / 0 |
| book:36190 | 1 | 65 / 25 | 65 / 25 | 40 [40, 40] | 1 / 0 / 0 |
| book:1400 | 1 | 81 / 55 | 81 / 55 | 26 [26, 26] | 1 / 0 / 0 |
| book:1342 | 1 | 72 / 21 | 72 / 21 | 51 [51, 51] | 1 / 0 / 0 |

## E8 and instrumentation

E8: {"K0": {"component_means": {"background:R2": 0.0, "background:R3": 0.3722518840562191, "background:different_reader": 0.08460035100909663, "copied_aligned:R2": 0.0, "copied_aligned:R3": 0.0, "copied_aligned:different_reader": 0.0, "copied_misaligned:R2": 0.0, "copied_misaligned:R3": 0.0, "copied_misaligned:different_reader": 0.0, "one_copied:R2": 0.0, "one_copied:R3": 0.0, "one_copied:different_reader": 0.015407986111111112}, "mean": 0.47226022117642685, "missing": 0}, "LF4": {"component_means": {"background:R2": 0.0, "background:R3": 0.0873254974999161, "background:different_reader": 0.05006493506493506, "copied_aligned:R2": 0.0, "copied_aligned:R3": 0.0, "copied_aligned:different_reader": 0.0, "copied_misaligned:R2": 0.0, "copied_misaligned:R3": 0.0, "copied_misaligned:different_reader": 0.0, "one_copied:R2": 0.0, "one_copied:R3": 0.0, "one_copied:different_reader": 0.0029069767441860465}, "mean": 0.1402974093090372, "missing": 0}}

Reader, history, and guard diagnostics: {"K0": {"bank_endpoints": 0, "depth:0": 4399, "depth:1": 1455, "depth:2": 982, "depth:3": 2380, "effective_equal:False": 4275, "effective_equal:True": 4941, "endpoints": 18432, "historical_R2": 0, "history_equal:False": 9119, "history_equal:True": 97, "previous_equal:False": 8595, "previous_equal:True": 621, "raw_equal:False": 4275, "raw_equal:True": 4941, "redirect_endpoints": 0}, "LF4": {"bank_endpoints": 12009, "depth:0": 4399, "depth:1": 1455, "depth:2": 982, "depth:3": 2380, "effective_equal:False": 7364, "effective_equal:True": 1852, "endpoints": 18432, "historical_R2": 0, "history_equal:False": 6836, "history_equal:True": 2380, "previous_equal:False": 8945, "previous_equal:True": 271, "raw_equal:False": 7342, "raw_equal:True": 1874, "redirect_endpoints": 386}}

All-return provenance and relation: {"background": {"K0:R3": 505, "K0:different_reader": 89, "LF4:R3": 185, "LF4:different_reader": 66}, "copied_aligned": {}, "copied_misaligned": {"LF4:different_reader": 1}, "one_copied": {"K0:different_reader": 34, "LF4:R3": 1, "LF4:different_reader": 21}}

Discordant-return provenance and relation: {"background": {"K0:R3": 471, "K0:different_reader": 89, "LF4:R3": 153, "LF4:different_reader": 64}, "copied_aligned": {}, "copied_misaligned": {"LF4:different_reader": 1}, "one_copied": {"K0:different_reader": 34, "LF4:R3": 1, "LF4:different_reader": 21}}

Absent-inclusive relation cross-tab: {"background|R3|R3": 32, "background|R3|absent": 471, "background|R3|different_reader": 2, "background|absent|R3": 153, "background|absent|absent": 6720, "background|absent|different_reader": 64, "background|different_reader|absent": 89, "copied_misaligned|absent|absent": 230, "copied_misaligned|absent|different_reader": 1, "one_copied|absent|R3": 1, "one_copied|absent|absent": 1398, "one_copied|absent|different_reader": 21, "one_copied|different_reader|absent": 34}

Lag profile: {"K0": {"opportunities:1": 288, "opportunities:10": 288, "opportunities:11": 288, "opportunities:12": 288, "opportunities:13": 288, "opportunities:14": 288, "opportunities:15": 288, "opportunities:16": 288, "opportunities:17": 288, "opportunities:18": 288, "opportunities:19": 288, "opportunities:2": 288, "opportunities:20": 288, "opportunities:21": 288, "opportunities:22": 288, "opportunities:23": 288, "opportunities:24": 288, "opportunities:25": 288, "opportunities:26": 288, "opportunities:27": 288, "opportunities:28": 288, "opportunities:29": 288, "opportunities:3": 288, "opportunities:30": 288, "opportunities:31": 288, "opportunities:32": 288, "opportunities:4": 288, "opportunities:5": 288, "opportunities:6": 288, "opportunities:7": 288, "opportunities:8": 288, "opportunities:9": 288, "returns:1": 51, "returns:10": 20, "returns:11": 18, "returns:12": 19, "returns:13": 16, "returns:14": 10, "returns:15": 18, "returns:16": 18, "returns:17": 18, "returns:18": 7, "returns:19": 11, "returns:2": 14, "returns:20": 15, "returns:21": 20, "returns:22": 11, "returns:23": 5, "returns:24": 8, "returns:25": 7, "returns:26": 16, "returns:27": 2, "returns:28": 11, "returns:29": 11, "returns:3": 51, "returns:30": 8, "returns:31": 9, "returns:32": 7, "returns:4": 41, "returns:5": 60, "returns:6": 28, "returns:7": 27, "returns:8": 24, "returns:9": 47}, "LF4": {"opportunities:1": 288, "opportunities:10": 288, "opportunities:11": 288, "opportunities:12": 288, "opportunities:13": 288, "opportunities:14": 288, "opportunities:15": 288, "opportunities:16": 288, "opportunities:17": 288, "opportunities:18": 288, "opportunities:19": 288, "opportunities:2": 288, "opportunities:20": 288, "opportunities:21": 288, "opportunities:22": 288, "opportunities:23": 288, "opportunities:24": 288, "opportunities:25": 288, "opportunities:26": 288, "opportunities:27": 288, "opportunities:28": 288, "opportunities:29": 288, "opportunities:3": 288, "opportunities:30": 288, "opportunities:31": 288, "opportunities:32": 288, "opportunities:4": 288, "opportunities:5": 288, "opportunities:6": 288, "opportunities:7": 288, "opportunities:8": 288, "opportunities:9": 288, "returns:1": 1, "returns:10": 20, "returns:11": 25, "returns:12": 12, "returns:13": 19, "returns:14": 12, "returns:15": 18, "returns:16": 7, "returns:17": 13, "returns:18": 8, "returns:19": 7, "returns:20": 7, "returns:21": 13, "returns:22": 8, "returns:23": 2, "returns:24": 7, "returns:25": 4, "returns:26": 6, "returns:27": 6, "returns:28": 7, "returns:29": 2, "returns:3": 10, "returns:30": 9, "returns:31": 7, "returns:32": 3, "returns:4": 2, "returns:5": 5, "returns:6": 4, "returns:7": 6, "returns:8": 10, "returns:9": 14}}

## Individual groups

| ID | Book | K0 | LF4 | gap | E8 K0 / LF4 | eligibility |
|---:|---:|---:|---:|---:|---:|---:|
| 361010000 | 5186 | 67 | 18 | 49 | 0.4626865671641791 / 0.05555555555555555 | 0 |
| 361010001 | 11940 | 92 | 43 | 49 | 0.5543478260869565 / 0.06976744186046512 | 0 |
| 361010002 | 13691 | 125 | 35 | 90 | 0.424 / 0.05714285714285714 | 0 |
| 361010003 | 13920 | 64 | 33 | 31 | 0.6875 / 0.2727272727272727 | 0 |
| 361010004 | 36190 | 65 | 25 | 40 | 0.36923076923076925 / 0.12 | 0 |
| 361010007 | 1400 | 81 | 55 | 26 | 0.5925925925925926 / 0.12727272727272726 | 0 |
| 361010008 | 1342 | 72 | 21 | 51 | 0.2361111111111111 / 0.23809523809523808 | 0 |
| 361010009 | 5186 | 62 | 44 | 18 | 0.45161290322580644 / 0.18181818181818182 | 0 |

Group is the unit. Class means add; medians do not. Signed shares are not probabilities. These are descriptive synthetic supplied-key counts, not a family test, Eye likelihood, causal effect, or recovery-gate result.
