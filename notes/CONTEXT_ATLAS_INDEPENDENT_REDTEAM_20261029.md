# Independent AC3/DC3 atlas reconstruction — step 311

The same saved synthetic cohort was rebuilt and reconciled: **32 groups, 192 packets, zero physical residuals**, zero doubles, and no unknown closures. All historical b, C6, S2, E8, opportunity, passage-map, and six floor decisions agree at the stated numerical tolerance. No readable Eye text appeared; no Eye input was read or fitted. This is conditional same-cohort verification, not an independent corpus replication or recovery-gate credit.

The first step311 checkpoint was prematurely reported as incomplete after only a partial physical pilot. On explicit continuation, the missing detector, graph, fixtures, full pilot, main replay, independent regeneration and reconciliation were completed under the original start and cap. The earlier checkpoint and its commit remain in history.

## Model, chronology and controls

Start 2026-10-29 21:03:33 UTC, UTC charged as awake time; hard cap 10,800 seconds with a 1,200-second delivery reserve, one worker and numerical pools set to one. The [protocol](../results/context_atlas_independent_redteam_20261029/PROTOCOL.md) fixes the model and outputs. Each reset body emits `G[r[a]]` before `G_new[x]=G_old[U(x)]`, with initial context `(A,A,A)` where A is alphabet size and later context uses physical `pi[a]` names. Naming controls consistently map readers/actions/context. A keyed context chart `p` gives `U(x)=p[(alpha*p^-1(x)+beta) mod 83]`; AC3 chooses alpha uniformly from 1..82, DC3 maps draw 0 to -1 and 1 to +1, then chooses beta. The whole reader bank is checked for ejection; proposals cap at 100,000, repeated `(context,a)` reuses the action, and there is no online guard. Compact-JSON SHA-256 tags, first four digest bytes little-endian, Mulberry32 integer sampling, descending Fisher–Yates and chart namespace 258000000 are fixed; synthetic fixtures use 311000000.

The new gather and location-state traversals share the newly written chart/action generator, RNG, key validation and naming adapter; their physical deck representations and update operations differ. They therefore do not independently validate that shared generator. The generator was written after exposure to the authenticated predecessor transition definition; this is informed same-cohort work. TB3 uses its supplied per-letter actions and readers.

Controls cover tag/RNG vectors and integer bounds, Fisher–Yates, sentinel state, forced rejection, both DC3 signs, alpha/beta order, pull/inverse updates, action reuse, naming, synchronized-history covariance, 127 five-site and 121 three-letter short round trips per atlas arm, lag boundaries and missing E8. A separate exhaustive small-window oracle checks the equality detector. Graph fixtures check map consistency, noncommuting maps, offset and extra floors, a triangle veto, 69 cycle certificates, and UNKNOWN closure behavior. A 192-row serialized synthetic fixture ran through both traversals, counters, exporter, reload, historical-format comparator, aggregate tables, report and clean regeneration; byte identity and the corruption cases are listed in [FIXTURES.json](../results/context_atlas_independent_redteam_20261029/FIXTURES.json). A 32-group known E8 shift produced 32 positive contrasts, while the no-shift control produced 32 ties. No p-value or promotion rule was added.

The first hand-computed Fisher–Yates fixture expectation was wrong and was corrected before the complete controls. An initial complete pilot ran 21:09–21:11; before freeze, per-pair lag records and explicit triangle certificate replay were added, the affected fixtures were rerun, and the full pilot repeated 21:12:10–21:13:13. The final [pilot](../results/context_atlas_independent_redteam_20261029/PILOT_COMPLETE.json) had 48 packets, 49,296 characters, zero residuals/doubles, 1,302 checked witnesses and no unknown closures. At freeze, 10,187.6 seconds remained; twice the 508.8-second pilot-based main-plus-regeneration forecast plus the 1,200-second reserve was 2,217.5 seconds. Code, protocol, selector, controls and pilot hashes are in [FREEZE_311.json](../results/context_atlas_independent_redteam_20261029/FREEZE_311.json).

Main ran 21:13:52–21:19:07. [OUTPUT_SEAL_311.json](../results/context_atlas_independent_redteam_20261029/OUTPUT_SEAL_311.json) sealed measurements, summary and prose report at 21:19:11 before historical outputs were opened. The clean rebuild ran 21:19:15–21:25:57 and all three deterministic products were byte-identical. Main took 315.1 seconds and clean rebuild 401.7 seconds. The longer second run remained inside the cap and delivery reserve.

## Results

Positive paired differences mean TB3 E8 is higher. Signs use tolerance 1e-12; E8 is missing when its first-four-bin return count is zero. Lag rates are occupancies. The central ranges in the sealed summary are rank endpoints at ceil(.025n) and ceil(.975n), with missing counts separate.

| Stratum | AC3 mean / median; positive / negative / tie | DC3 mean / median; positive / negative / tie |
|---|---|---|
| Original all 32 | .256853 / .333333; 24 / 8 / 0 | .291407 / .309091; 26 / 6 / 0 |
| Control all 32 | .270310 / .329293; 27 / 5 / 0 | .250936 / .276282; 26 / 6 / 0 |
| Original EN 16 | .200760 / .228523; 11 / 5 / 0 | .218102 / .206752; 11 / 5 / 0 |
| Original FI 16 | .312945 / .381558; 13 / 3 / 0 | .364712 / .320417; 15 / 1 / 0 |
| Control EN 16 | .348210 / .384783; 14 / 2 / 0 | .296445 / .300758; 14 / 2 / 0 |
| Control FI 16 | .192409 / .228912; 13 / 3 / 0 | .205427 / .237121; 12 / 4 / 0 |

| Arm | b median | C6 median | S2 median | early median | E8 median | Six floor hits | Joint |
|---|---:|---:|---:|---:|---:|---|---:|
| TB3 | 217.781 | 91.159 | 34.5 | 14 | .471743 | 29 / 30 / 31 / 29 / 30 / 14 | 14 |
| AC3 | 82.100 | .295 | 11 | 1 | .121429 | 21 / 22 / 20 / 21 / 21 / 18 | 17 |
| DC3 | 81.816 | 2.284 | 11 | 1 | .091667 | 22 / 24 / 24 / 22 / 23 / 21 | 19 |
| TB3 control | 243.174 | 120.531 | 32.5 | 14 | .426407 | 28 / 29 / 30 / 28 / 29 / 18 | 16 |
| AC3 control | 74.994 | -5.675 | 11 | 1 | .088462 | 19 / 20 / 18 / 18 / 18 / 19 | 14 |
| DC3 control | 82.574 | 2.284 | 11.5 | 1.5 | .133929 | 21 / 22 / 21 / 21 / 21 / 20 | 18 |

Floor order is passages≥18, extras≥13, offsets≥4, closures≥69, noncommuting≥119, triangle agreements≥25 with zero-disagreement veto; joint means all six. Each all-language cell has 32 observations and zero missing E8. Of 192 closures, 53 are EXACT and 139 AT_LEAST69; zero are UNKNOWN. UNKNOWN would be retained separately, never treated as either a hit or a verified miss. Exact paths need not match; the new 69-cycle witnesses are individually checked.

## Reconciliation and limitations

The [authentication receipt](../results/context_atlas_independent_redteam_20261029/AUTHENTICATION.json) records exact input paths, sizes and hashes. All nine requested predecessor documents matched commit `1a03eb3f`, and seven allowed packet/source/job/closure inputs matched the published manifest before copying. After sealing, historical `generated/main/scores.jsonl` matched `fc814cf0acbbcb1f4accce8fead88825b1f6141d61a4b7440adf7c301daa1061`; both historical summary files matched `5e94b3dc0bb8f2eff9b98f014e598d74ad50685635adac80b3cb39f326af63ea`. No other historical scientific outputs were opened.

The frozen comparator agreed on all available named scalar and structure values; the historical scores do not contain flatness, bc, T_b, T_bc, EW_b, per-pair lag arrays or a joint floor intersection, so those are not claimed as historical field comparisons. The [schema-aware reconciliation](../results/context_atlas_independent_redteam_20261029/RECONCILIATION.json), written after seal and historical exposure, independently checked all 192 joins and integer b/C6 numerators and denominators, S2/early and opportunity counts, all six floor decisions and joint decisions, 6,260 passage maps and their distinct/strength/literal fields, exact or threshold closure results, 18 strata tables, and all paired contrasts using rational counts. Old and new map sets agree; closure statuses match 53 EXACT and 139 AT_LEAST, without requiring the same certificate path or internal traversal-node count. All 18 historical strata agree on central endpoints, means, medians, missing counts, floor counts and vetoes; all 12 paired strata agree on means, medians, endpoint values and signs at 1e-12.

The first post-seal audit incorrectly compared endpoint lists exactly after recomputing differences as rational fractions; [its retained receipt](../results/context_atlas_independent_redteam_20261029/RECONCILIATION_ATTEMPT1.json) records eight discrepancies of approximately 10⁻¹⁶ caused by rounding the fraction once versus subtracting two binary floating-point ratios. The audit was corrected to apply the frozen tolerance elementwise and passed. No frozen measurements or report bytes were corrected after historical exposure; the extra schema-aware audit and its correction are explicitly informed work.

Definition-only exposure included the step258 atlas and scalar conventions, the exact TB3 codec lines, the canonical definition sheet and its pinned detector/card definition dependencies. The old canonical detector and card implementation were read for definition details before the new detector was completed; no predecessor step258 scoring, structure, aggregate, or validation implementation was read or executed. See the earlier checkpoint commit for exact exposure hashes; the canonical detector and card hashes are `1fea672fb215dec38e7c9a64ef6888e5bd05c1059eba9d19ce8efa1c3d53cdaa` and `63a17bac5878b6de1cea49c43ca8ed0b92fa4fbf278b370e7b71d754f98b48ab` respectively. No predecessor generator or driver was executed.

These results cannot repair the historical step225 preparation defects or establish joint Eye compatibility, a universal tradeoff, cipher recovery or family exclusion. The shared historical source/key streams and the predecessor transition-definition exposure remain conditioning and independence limits.

## Reproduction

The copied bulk inputs and outputs stay ignored; [GENERATED_MANIFEST.json](../results/context_atlas_independent_redteam_20261029/GENERATED_MANIFEST.json) records their hashes and sizes. Recreate a fresh empty output directory and run the commands below sequentially with numerical pools and `UV_THREADPOOL_SIZE` set to one and TMPDIR/XDG_CACHE_HOME under this task's generated directory. `authenticate.py` rechecks the original commit and copied files; `reconcile_informed.py` requires the three authenticated historical outputs and should only be run after the new seal.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/authenticate.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/controls.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/graph_controls.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/fixtures_full.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/run_stage.py pilot results/context_atlas_independent_redteam_20261029/generated/your_pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/run_stage.py main results/context_atlas_independent_redteam_20261029/generated/your_main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/seal.py results/context_atlas_independent_redteam_20261029/generated/your_main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/run_stage.py main results/context_atlas_independent_redteam_20261029/generated/your_clean
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/context_atlas_independent_redteam_20261029/reconcile_informed.py
```

NEXT: Test the unchanged atlas contrasts on a separately frozen public-corpus cohort with independent source and key streams, while retaining the same full validation barrier.
