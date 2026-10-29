import sys,json,collections,platform,hashlib,time
from pathlib import Path
import numpy,scipy
from stage254 import O,G,dump,pin,clock
from production254 import verify_seal
clock('delivery before')
for f in ['MAP_SEAL.json','PREDICTION_SEAL.json','OUTPUT_SEAL.json']:verify_seal(O/f)
assert json.loads((O/'INDEPENDENT_AUDIT.json').read_text())['status']=='PASS'
files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];dump(O/'GENERATED_MANIFEST.json',dict(files=files,python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,scope='task-local ignored bulk; no historical generated files are modified'))
map=json.loads((O/'MAP.json').read_text());groups=collections.defaultdict(list)
for x in map:groups[(x['study'],x['proxy'])].append(x)
lines=[]
for (study,proxy),rr in sorted(groups.items()):
 first=lambda func: next((str(x['n']) for x in rr if func(x)), '—')
 lines.append('| '+study+' '+proxy+' | '+' | '.join(f"{x['inclusion']:.3f}" for x in rr)+' | '+first(lambda x:x['inclusion']>=.80)+' / '+first(lambda x:x['inclusion']>=.95)+' | '+first(lambda x:1-x['inclusion']>=.80)+' / '+first(lambda x:1-x['inclusion']>=.95)+' |')
head='| Proxy | 32 | 48 | 64 | 96 | 128 | 192 | 256 | 384 | 512 | 768 | 1024 | First inclusion ≥.80 / ≥.95 | First exclusion ≥.80 / ≥.95 |\n|---'+ '|---'*13+'|\n'
bounds=json.loads((O/'CATEGORY_BOUNDS.json').read_text());br=[x for x in bounds if x['study']=='234' and x['proxy']=='TB3'];r=json.loads((O/'FRESH_RESULT.json').read_text()); pred=json.loads((O/'PREDICTIONS.json').read_text())
text='''# S2 containment power map — step 254

Synthetic-only conditional plug-in study, 2026-10-29. No Eye input was read or fitted, and no readable plaintext was sought or produced. This is a sampling-distribution calculation under saved proxies, not an Eye probability, mechanism selection, onset-gain test, card modification, or cipher recovery claim.

## Definition and exact law

For each ciphertext pair with a positive shared prefix and a genuine first mismatch at zero-based d, S2 counts equalities at d+k for k=1..32 where both positions exist. Each selected packet was recounted independently from ciphertext with clipping. For n observations, ranks are kL=ceil(n/40), kU=ceil(39n/40), one-based and inclusive. Put L=#(S2<66), E=#(S2=66). Containment occurs iff L+E≥kL and L<kU. The disjoint exclusions are L+E<kL (66 below the interval) and L≥kU (66 above the interval). We calculate their exact category-count probabilities by convolving binomial marginal distributions within strata, and subtract both tails from one; this is algebraically the multinomial/category-count law, with no normal approximation. Numerical sums use SciPy's stable binomial PMFs and convolution; independent conditional-CDF sums reproduce all 154 cells to 1e-11. The full numeric map, both exclusion tails, pooled-iid sensitivity and bounds are in [MAP.json](../results/s2_containment_power_map_20261029/MAP.json).

## Balanced inclusion probabilities

Each row uses n/2 EN and n/2 FI draws from its own saved proxy. Assignment controls remain separate. Grid crossings are first grid points, not monotonic guarantees; a dash means none through 1024. Exclusion is the sum of the two disjoint tails.

'''+head+'\n'.join(lines)+'''

The primary 234 TB3 proxy reaches .80 at 192 and .95 at 1024, but falls from .810 at 192 to .800 at 256 because empirical ranks change discretely. Fixed nine-book allocation gives inclusion .658 at 64, .815 at 192, and .969 at 1024; all allocations and grid values are in [BOOK_SENSITIVITY.json](../results/s2_containment_power_map_20261029/BOOK_SENSITIVITY.json). Unbalanced pooled iid values are labelled sensitivity only. These calculations condition on estimated distributions, independence within each stratum, source/book schedule and the model that produced the saved samples.

## Tail uncertainty

Per proxy, two-sided Clopper–Pearson intervals for P(S2<66) and P(S2≤66) in both languages use Bonferroni alpha .0125 for each interval, giving at least 95% simultaneous coverage for those four quantities. We propagate worst marginal exclusion tails at the interval endpoints and combine them conservatively by a union bound; the resulting inclusion range need not be attainable jointly. All estimates and bounds for all proxies appear in [CATEGORY_BOUNDS.json](../results/s2_containment_power_map_20261029/CATEGORY_BOUNDS.json). For 234 TB3, EN counts are 121/0/7 below/equal/above, FI 126/1/1, each n=128. EN P(<66) and P(≤66) bounds are [.8739,.9831]; FI bounds are [.9316,.9991] and [.9453,1.0000]. At n=192 the plug-in inclusion is .8095 but the conservative range is [.0289,1]; thus the uncertainty can reverse the ≥.80 inclusion conclusion. At n=1024 the range is approximately [0,1] despite the .9685 plug-in. This sensitivity is broad, not a confidence interval for an Eye probability. A zero observed tail in 16 samples is not proof of a zero population tail; for 229 TB3-S0 FI, all 16 were below and the simultaneous bound for P(≤66) starts at .7282.

## Controls and fresh check

Tiny exhaustive sorted-sample products, ties, degenerate masses, ceiling boundaries and unequal-stratum rational calculations passed. Fixed below and two-sided laws gave ≥.9999 correct classification at n=64 and 128 across 16,384 simulations, with a predeclared simultaneous Hoeffding error bound .024; these are measurement controls, not natural-family power. Five independent 4,096 sorted-sample simulations agree with exact cells within 99.9% Monte Carlo intervals. Before production, the actual map writer and packet finalizer were rehearsed, including duplicate/missing identities, corrupt hash/count, zero opportunity, worker failure, truncated writer and deadline. Eight separate pilot packets passed physical decode, re-encryption and recount. The full pipeline forecast was 1,250 seconds against the 3-hour limit; development faults and repairs are retained in [DEVELOPMENT.md](../results/s2_containment_power_map_20261029/DEVELOPMENT.md).

The fresh job list, 234-only predictions, providers, allocation, and settings were sealed before any main draw. The sealed pooled probability was .6644, with 95% predictive count intervals [59,64]/[0,2]/[0,5] for below/equal/above. Observed counts were 60/0/4 and the empirical interval was [15,77], containing 66. EN prediction was .8346, count intervals [27,32]/[0,0]/[0,5]; observed 31/0/1, interval [11,69]. FI prediction was .3959, intervals [30,32]/[0,2]/[0,2]; observed 29/0/3, interval [15,78]: two linked category counts missed. Misses were retained without tuning or replacement. One cohort is a check of counts, not validation of a probability curve.

All 64 fresh packets (65,728 characters) passed independent physical decode and re-encryption, legal actions, no doubles, opening relations, direct S2 recount and reconstruction of 64 accepted and 61 rejected edit plans. Eight seeds replayed exactly and all 64 regenerated exactly in a separate directory. All 896 saved packets were recounted against both saved S2 fields; 32 groups of 12 in 229 and 256 paired 234 groups, book/language identities and full-path study pins were checked. Runtime reads were covered by the authenticated 234 closure. Input, pipeline, predictions, and output seals were reverified, and a separate conditional-binomial table audit passed. No post-freeze scientific or integrity discrepancy was found; the Finnish prediction miss is an observed statistical outcome, not a validation failure. The [reproduction instructions](../results/s2_containment_power_map_20261029/REPRODUCE.md), compact receipts and ignored-output SHA256/size manifest preserve the exact closure.
'''
Path('notes/S2_CONTAINMENT_POWER_MAP_20261029.md').write_text(text)
Path('notes/pending/step254_IDEAS_ROWS.md').write_text('''# Step 254 pending Tier 1 rows

| Tier | Idea | Outcome | Evidence |
|---|---|---|---|
| 1 | Exact sample-size map for S2 empirical-interval containment under the preserved 229 and 234 synthetic proxies | Conditional only: 234 TB3 balanced plug-in first reaches 80% at n=192 and 95% at n=1024; simultaneous tail uncertainty can reverse the 80% conclusion. | notes/S2_CONTAINMENT_POWER_MAP_20261029.md; results/s2_containment_power_map_20261029/ |
| 1 | Prospective 64-packet TB3 prediction check | Pooled 60/0/4 below/equal/above, interval [15,77]; FI 29/0/3 missed two linked presealed count intervals. | Same report and PREDICTIONS.json / FRESH_RESULT.json |

The number of packets needed depends strongly on the underlying synthetic distribution, and the saved samples leave its tail probabilities uncertain. The fresh 64-packet pooled interval contained 66, while the Finnish tail count exceeded its pre-draw prediction; this single cohort does not validate the full probability curve.
''')
compact=[p for p in sorted(O.iterdir()) if p.is_file() and p.name not in ['FINAL_SEAL.json','CLOCK.jsonl']];dump(O/'FINAL_SEAL.json',dict(status='SEALED',files=[pin(p) for p in compact]));clock('delivery checkpoint')
