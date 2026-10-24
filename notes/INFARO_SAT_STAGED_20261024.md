# Staged industrial-solver in-faro test, October 24, 2026

**Every staged in-faro call and the optional general-shuffle triangle timed out. The model remains undecided: existence and normalized survivor counts are UNKNOWN.** No Eye satisfying assignment, contradiction, forced cut or new letter relation was established. [Summary](../results/infaro_sat_staged_20261024/SUMMARY.json). The original-key gate remains unchanged.

## Authorization, timing and inputs

Owner/orchestrator-authorized Tier 1 necessary-condition test, following [the earlier joint test](INFARO_JOINT_TEST_20261024.md). Start **13:01:50 UTC**, hard deadline **17:01:50 UTC**, October 24, 2026. Initially clean `main` at `2c65e09`; one worker, no delegation or concurrent implementation worktree. A target call and independent public-control calls may run as separate capped processes, with no shared mutable output paths. The standard process helper failed before launching; the approved execution fallback worked. No external post, contact, game process, Steam login, login-dependent download, private fixture access or historical answer access is authorized or performed.

The only executable Eye input is the already exposed [public VALUES projection](../results/fresh_eyes_20261024/VALUES.json), SHA-256 `7515923b346385673682cf0002aca486b622d7fb29dcb96b4f3dde8e16da2aea`. All nine messages and their structural properties were already exposed; no blinded or fresh held-out success is claimed. Historical scripts and receipts remain unchanged, with [baseline hashes](../results/infaro_sat_staged_20261024/BASELINE.json). The IDEAS ledger, research map, REPORT, SOURCES and exact prior formulation were inspected before solving.

## Exact family and staged geometry

The family is unchanged: 83 distinct labels in 83 slots; c0 external metadata; one common unknown reset before c1; headers retained and state carried into the body; post-update emission from fixed slot zero. For slots and cuts `0..82`:

```text
C(x) = x+1 mod83
H = [42,0,43,1,...,82,40,41]
F_q(x) = H((x+q) mod83)-q mod83
D <- D o F_q; emit D(0)
```

One shared bank has at most 30 cuts and pairwise distinct emission sites `F_q(0)`. This contains the EN27/FI30 cases without assigning names to letters. The 83 cuts have 81 distinct read sites; cuts 0, 81 and 82 share site 42. Common ciphertext prefixes identify action histories only under this injective-bank/common-reset premise. Strong passage entries remain free; only the suffix actions are equated. Equal-output isomorphs do not authenticate those plaintext premises.

| Stage | Maps | Original c-index spans, half-open | Events through endpoints |
| --- | --- | --- | ---: |
| a | A | E4[68:102), W4[71:105) | 205 |
| b | B | W4[34:67), E5[33:66) | 131 |
| b | C | W4[68:101), E5[66:99) | 198 |
| b | D | W1[29:57), E2[34:62) | 117 |
| b | E | E4[68:98), E5[69:99) | 195 |
| c | A/C/E | Late E4/W4/E5 triangle, jointly | 303 |
| d | A/B/C/D/E | All five strong passages, jointly | 420 |

All c1-to-endpoint outputs and actual intervening histories are included, not merely independent sparse permutation maps. [Geometry receipt](../results/infaro_sat_staged_20261024/STAGE_GEOMETRY.json). The triangle stage contains the late A/C/E network; early B is added in the all-passage stage. The other 607 post-marker outputs remain outside stage d.

## New encoding and valid symmetries

[CP-SAT runner](../scripts/infaro_sat_staged_20261024.py), using [official OR-Tools integer/status conventions](https://developers.google.com/optimization/cp/cp_solver), OR-Tools 9.15.6755, native bounded integer variables and lazy order literals. Every live label coordinate is bounded in `0..82`, one native all-different constraint specifies the unknown normalized reset, and each action is enforced by a small exact integer system. Unlike the old multiplexer/bit-vector circuit, the fixed in-faro inverse uses only three pieces:

```text
u = (p+q) mod83
H^-1(u) = 2u+1     for 0<=u<=40
          82       for u=41
          2u-84    for 42<=u<=82
y = (H^-1(u)-q) mod83
```

For binary input/output wraps `a,b`, high-piece flag `h` and special flag `s`, the exact equations are:

```text
u = p+q-83a,  0<=u<83
h => u>=42; s => u=41; neither => u<=40; at most one(h,s)
y = 2p+q+1-166a-85h-s+83b,  0<=y<83
```

Here `p` and `y` are a label's positions before and after the action. Propagating all live labels through bijections preserves distinctness; dropping a coordinate after its last relevant observation is exact. Unobserved reset labels can be extended bijectively and need not create permutation-completion symmetry.

There are three separate symmetry considerations:

* Slot rotation sets the read slot to zero, with the corresponding transformation of cuts and deck.
* All participating streams have one common first action. Absorb it into `D1=D0 o F_q1`, fix the common first emitted label at position zero in D1, and omit q1. It can use any later bank cut, so this does not increase capacity or change feasibility. This is the retained reset ambiguity, not original-key recovery. Fixing the complete initial deck to identity or fixing an arbitrary first cut to zero for fixed H would be invalid, and is not done.
* Sort a 30-entry cut bank strictly and let anonymous action variables select its entries. Every used bank of at most 30 cuts extends to 30 distinct read sites for this fixed H, so unused extension entries do not narrow existence. Sorting removes named-letter permutations. Full solution counts would still need to quotient unused extensions; no such count is claimed.

The strongest-pair Eye model has 39,080 bounded variables and 6,471 live equations. A diagnostic compilation of the old formulation on the full-size public pair produced 1,389,715 Boolean variables and 9,701,556 clauses; the new CP model for that same public packet has 42,115 bounded variables and 6,976 live equations. Native integer counts and Boolean counts are different units, and CP presolve may introduce further literals. Native arithmetic, smaller banks, valid gauge elimination and an eight-worker industrial portfolio nevertheless reduce encoding overhead substantially. These size comparisons are not a demonstrated runtime speedup; the free public controls determine the practical limit below.

[CaDiCaL runner](../scripts/infaro_cadical_staged_20261024.py) independently compiles the immutable prior equations with Z3's circuit tactics and decides the CNF using CaDiCaL 1.9.5 through [python-sat 1.9.dev17](https://pysathq.github.io/docs/html/api/solvers.html). Z3 does not decide that path. The 293,271,910-byte diagnostic CNF remains ignored. Its public pair run reaches its outer process cap, so this large compilation is not used for the Eye stages.

## Validation and preserved failures

All 6,889 scalar inverse cells agree with direct permutation inversion. Exhaustive five-slot enumeration covers every physical reset, every legal two-cut bank and every three-action word: 80 of 125 output packets are possible. Both the independent CaDiCaL encoding and CP-SAT agree on all 125, before and after first-action normalization and after sorted-bank symmetry breaking. [Final dual-oracle receipt](../results/infaro_sat_staged_20261024/TINY_DUAL_SORTED_V4.json).

The new CP encoding also agrees with the earlier exact branch/suffix toy oracle on all 625 packets: 172 possible and 453 impossible, over all 12,360 physical reset/cut/word cases. Each branch has three events, one shared first event, free entries and a common final action. Every positive is literally replayed, testing both first-action normalization and shared-action unions after divergence. [Joint oracle](../results/infaro_sat_staged_20261024/JOINT_TINY_ORACLE.json). This revalidates a known public control against new code rather than claiming a new cipher result.

The full 420-event public geometry uses freshly seeded artificial action strings and public known keys. The final formulation finds and independently replays one 83-slot plant with root/cut hints and two fully free five-slot plants, all within the Eye-stage solver limits. Hints are disclosed; they do not constrain the model. These validate semantic satisfiability, not practical free 83-slot recovery. [Final controls](../results/infaro_sat_staged_20261024/SORTED_CONTROLS_V4.json). A deliberately inconsistent full-size passage map is refuted; the tiny oracle also refutes all 45 physically impossible packets without relying solely on that structural precheck.

A further [full83 arithmetic control](../results/infaro_sat_staged_20261024/ARITHMETIC_CONTROLS.json) supplies the artificial action words, leaves the reset deck unknown, uses no hints, and finds/replays all 420 outputs in 9.094 seconds. Changing W1 c25 from label 4 to label 42, outside all passage-map comparisons and without an adjacent double or accidental prefix merger, yields zero structural-precheck conflicts. Both the piecewise arithmetic model and an independently encoded inverse-permutation table model refute it within 30-second solver caps. A direct public permutation-product certificate requires label 42 at normalized reset positions 0 and 27 simultaneously. This tests the actual 83-slot arithmetic rather than only the isomorph precheck; it remains a supplied-word control and earns no original-key gate credit.

The earlier unsorted full-size free controls time out at 60 seconds on pair, triangle and all passages, while the hinted plant succeeds. The final automatic free controls also time out at 120 seconds on all three scopes, and chronological cut-first search times out at 60 seconds on all three and on the smaller D geometry. No cut-first Eye call is released. [Automatic controls](../results/infaro_sat_staged_20261024/FINAL_FREE_CONTROLS.json), [cut-first controls](../results/infaro_sat_staged_20261024/FIXED_PUBLIC_PREFLIGHT_V2.json), [D preflight](../results/infaro_sat_staged_20261024/FIXED_PUBLIC_D.json). There is no claimed original-key capability or gate credit.

One pre-target sorted-bank revision failed due to an uninitialized return variable; its error/end receipts and source are preserved. The initialization was fixed, and the exhaustive and full-geometry validation was repeated before any Eye call. A public invocation accidentally omitted the cut-first option and was stopped after identifying only its own child process; its failed end receipt and partial logs are preserved. [Implementation limits](../results/infaro_sat_staged_20261024/IMPLEMENTATION_LIMITS.json). Earlier successful, failed and capped results are not overwritten. Dependency manifests, intermediate sources, formulas and logs remain ignored with hashes.

## Results and predictions

| Stage | Result | Solver cap | Actual solver wall time | Normalized assignment count |
| --- | --- | ---: | ---: | --- |
| a: E4/W4 (A) | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_A_CP.json)** | 600s | 601.281s | Unknown |
| b: early W4/E5 (B) | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_B_CP.json)** | 300s | 300.844s | Unknown |
| b: late W4/E5 (C) | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_C_CP.json)** | 300s | 300.968s | Unknown |
| b: W1/E2 (D) | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_D_CP.json)** | 300s | 300.344s | Unknown |
| b: E4/E5 (E) | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_E_CP.json)** | 300s | 300.719s | Unknown |
| c: late A/C/E triangle | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_TRIANGLE_CP.json)** | 600s | 601.250s | Unknown |
| d: all five passages | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_ALL_CP.json)** | 900s | 902.140s | Unknown |
| optional: general-H triangle | **[TIMEOUT](../results/infaro_sat_staged_20261024/EYE_GENERAL_TRIANGLE_CP.json)** | 300s | 315.484s | Unknown |

All eight calls return CP-SAT UNKNOWN at their declared limits. Every call has a distinct outer process cap, an absolute UTC guard and immutable start/end/formula/log receipts; all target child processes finish normally. Solver interruption and cleanup overhead is included in the actual times above, reaching about 15.5 seconds for the general model. No limit was extended or target restarted. No primary target UNSAT occurred, so no independent target exclusion proof is available; no target SAT occurred, so no forced-cut complement query or solution enumeration was released. These caps do not exclude or authenticate in-faro, and the stronger encoding does not decide the research question.

The known in-faro prediction of no adjacent equal outputs is checked on the named all-nine projection. This was already selected evidence, not a fresh prediction. The earlier simultaneous parity-completion certificates remain historical; sparse maps cannot test that stronger prediction. No new prediction from a completed fit is claimed because every target stage timed out.

## Optional general fixed shuffle

The general model replaces H with one unknown 83-permutation and uses exact element constraints, the same histories and a shared bank with at most 30 cuts. It does not assume an arbitrary H has 30 distinct emission sites, so it retains the used-cut-set formulation. The simultaneous transformation `H -> C^-s H C^s`, `q -> q-s` leaves all physical actions unchanged; requiring one used cut zero partially reduces that redundancy, since several used cuts can supply that anchor. The common-first-action normalization also applies. No complete quotient count is attempted.

[Independent public controls](../scripts/infaro_general_controls_20261024.py) enumerate 540 physical three-slot cases for two two-output branches with a shared final action. All 81 output packets agree, with 27 possible. A full-size public triangle with H/action words supplied but reset deck unknown is SAT and independently replays all 303 outputs. [Controls](../results/infaro_sat_staged_20261024/GENERAL_CONTROLS.json). This explicitly supervised control is not free unknown-H recovery capability.

## Preservation and closeout

[Read-only verifier](../scripts/verify_infaro_sat_staged_20261024.py) checks the compact receipts, historical hashes, oracle totals, local formula/log hashes and known no-double prediction without solving or recovering anything. Public packages were installed anonymously into an ignored local venv; [compact dependencies](../results/infaro_sat_staged_20261024/DEPENDENCIES.json) hash the complete ignored file inventory.

No Eye decryption, full semantic key extraction or original-key gate credit/change. Historical sources/receipts remain unchanged. The Tier 1 ledger and five-sentence daily summary are updated in [IDEAS](IDEAS.md); no Tier 2 node or promotion is warranted. Final preservation, documentation/map and staged artifact-budget checks are recorded in [CHECKS](../results/infaro_sat_staged_20261024/CHECKS.json). Research finished at 14:23:37 UTC, before the unchanged hard deadline. The single best next agent-only task is the certified sparse letter-code bound with a tiny-field/certificate preflight, requiring new owner/orchestrator direction. This task supplies no original-key gate credit. Stop after commit/push; no further solver continuation is authorized by this report.
