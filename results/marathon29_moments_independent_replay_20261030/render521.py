"""Deterministic delivery rendering from sealed numerical and comparison receipts."""
import json,sys
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parent
rows=json.loads((R/'SUMMARY.json').read_text());ex=json.loads((R/'EXACT_SUMMARY.json').read_text());cmp=json.loads((R/'COMPARISON.json').read_text());pilot=json.loads((R/'PILOT.json').read_text());seal=json.loads((R/'INDEPENDENT_SEAL.json').read_text());recon=json.loads((R/'RECONSTRUCTION.json').read_text())
assert cmp['status']==recon['status']==pilot['status']=='PASS'
counts=sum(r['balanced']['status']=='PASS' for r in ex.values()); rises=sum(r['balanced']['late']>r['balanced']['early'] for r in rows.values())
cor=rows['COR30'];c=cor['balanced'];f=cor['fi'];o=[]
o.append(f'''# Step 521: independent rising-onset moment replay

No readable text appeared or was sought. The independently implemented synthetic census gives **{counts}/12 balanced primary passes**, with {rises} positive rises. COR30 has early {c['early']:.9f}, late {c['late']:.9f}, balanced ratio {c['ratio']:.9f}, Finnish-only ratio {f['ratio']:.9f}, isolated S2 {cor['S2']:.6f}, and tail mean {cor['tail']:.9f}. Its exact primary gate fails, even though the Finnish secondary ratio exceeds 1.5. The prior partial delivery stopped prematurely; the requested work continued under the original 05:59:26 UTC start and unchanged three-hour cap.

The numerical census was sealed at {seal['utc']} before inspecting the producer's detailed source, prediction and certificate tables. This is an **informed** independent implementation: step 504's headline outcomes, written MENU equations, THEORY and the historical public source law were known in advance. It is not blind evidence and supplies no Eye fit, recovered key, recovery-gate credit, new cipher signal or family-weight change.

The independent census covers 12 arms × 9 pinned books × 64 lags, and certifies all 864 first-eight-lag expectations and 12 balanced decisions as exact fractions. The primary rule requires early ≤ 0.05 and late ≥ 1.5 × early, with strictly positive late if early is zero. Books are equally weighted within language, then English and Finnish equally weighted. K and letter counts stay paired by book. The exact source is order-zero symbols and historical K, not a simulation of correlated natural prose.

| Arm | Early | Late | Ratio | Isolated S2 | Tail 33–64 | Gate |
|---|---:|---:|---:|---:|---:|---|
''')
for name,r in rows.items():
 b=r['balanced'];o.append(f"| {name} | {b['early']:.9f} | {b['late']:.9f} | {b['ratio']:.6f} | {r['S2']:.6f} | {r['tail']:.9f} | {b['status']} |\n")
o.append(f'''
[All balanced and language summaries](../results/marathon29_moments_independent_replay_20261030/SUMMARY.json), [exact gate fractions](../results/marathon29_moments_independent_replay_20261030/EXACT_SUMMARY.json) and the [bulk manifest](../results/marathon29_moments_independent_replay_20261030/GENERATED_MANIFEST.json) retain the 108 curves and 864 book/arm exact values. S2 is 36 times the sum of lags 1–32, not an observed group statistic.

The first EN/FI COR30 and first EN D41 pilot agreed with exact arithmetic within {max(x['max_error'] for x in pilot['cases']):.3g}; the slowest 64-lag float and 8-lag rational calculations took {max(x['float_seconds'] for x in pilot['cases']):.3f}s and {max(x['exact_seconds'] for x in pilot['cases']):.3f}s. The frozen two-census forecast, including comparison allowance, was {pilot['forecast_seconds_two_censuses_and_comparison']:.0f}s. Three-symbol rational physical path enumeration covered K masses at 1, 3 and beyond the four-lag horizon, differing and common rewards, and successive conjugation; two-symbol and N7/N8/N9 controls use legal injective readers and no-double actions. Gate controls include positive, negative, equality and zero-denominator cases; equal-book weighting was distinguished from pair pooling. Rehashed source, action, lag, exact, score, status and generated-numerical-prose mutations were rejected by the actual verifier. The independent N8 conveyor produces 0,0,0,0,1,1,1,1, with injective readers and universal no doubles. These are synthetic controls for this replay, not step 504's unrun prospective physical pilot.

All 24 A27/A30 action banks are permutations with injective readers and no adjacent doubles. A supplementary post-seal physical check matched 6,516 three-symbol paths across all four direct register formulas and their site representations. [Derivation](../results/marathon29_moments_independent_replay_20261030/DERIVATION.md) spells out the permutation and group conventions, right-updated-register to left-action conversion, exact moment recursion, and common-word output relabelling proof. The nine raw books and normalized bytes matched their historical pins; the K histogram receipt matches step 490's sealed digest. No fork census or corpus search was repeated.

After the seal, producer records were authenticated against committed step 504 files; the ignored rational bulk additionally matches both its certificate and generated manifest. The [comparison](../results/marathon29_moments_independent_replay_20261030/COMPARISON.json) matches all nine source laws, {cmp['float_lag_values']:,} floating lag values (maximum difference {cmp['max_abs_float_difference']:.3g}), {cmp['exact_lag_fractions']} exact fractions, 12 summaries and decisions, and the N8 witness. No discrepancy appeared. An empty-storage reconstruction independently recalculated the actions, sources, all curves, exact fractions and generated numerical prose; its [receipt](../results/marathon29_moments_independent_replay_20261030/RECONSTRUCTION.json) records the comparison.

For lags 9–64, a conservative absolute Float64 bound is 2×10⁻⁵ per lag under the standard round-to-nearest model: the largest source squared-mass sum is below 0.081, so the absolute unequal-operator amplification is below 1.177; bounding normalization, gathers, diagonal subtraction, rewards and 64 recursions by 10,000 unit roundoffs per step yields less than 1.66×10⁻⁵. This loose bound implies ±0.0231 for isolated S2 and ±0.000020 for the tail mean; the first eight and their gate decisions are exact. The much smaller observed producer difference is a comparison, not itself a rigorous error bound.

The producer's physical controls, eight-group power pilot and 32-group main/null runs remain NOT_RUN_RULE_STOP; this replay does not convert its later arithmetic audit into a prospective experiment. The inference is limited to the frozen finite menu and surrogate. No observed prose-group floors, physical-cohort power or unknown developer-cipher exclusion follows.

The numerical-prose consumer was frozen and mutation-tested before the pilot; this delivery renderer and the direct-register supplementary check were added after the numerical seal, and the delivery report was rebuilt byte-for-byte. One computational worker and one numerical thread were used. Public gmpy2 was installed into the authorized shared venv; caches and generated data are repository-local. An early Python invocation created bytecode in the task-owned results directory; it was removed during closeout and subsequent invocations suppress bytecode. No Eye data, private fixture, historical answer, game, save, login, external research post or other-process intervention was used. Shared ledger/map files were left for lane 1. [Commands and pins](../results/marathon29_moments_independent_replay_20261030/REPRODUCE.md) preserve chronology and reproduction.

NEXT: Test complete pinned-book fork trajectories under unchanged canonical K0 to separate source-memory effects from mechanism transport.
''')
Path(sys.argv[1]).write_text(''.join(o))
