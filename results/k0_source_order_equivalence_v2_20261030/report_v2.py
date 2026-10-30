import json,math
from pathlib import Path
import numpy as np
from scipy.stats import t,binomtest
from run_v2 import canon,save
P=Path(__file__).resolve().parent;G=P/'generated';T=json.loads((P/'TABLES.json').read_text());A=json.loads((G/'all_scores.json').read_text());B=json.loads((G/'rebuild/scores.json').read_text())
def floor_tables(rows):
 out={}
 for arm in ('WSH','LSH','INDEP'):
  n=[r for r in rows if r['arm']=='NAT'];v=[r for r in rows if r['arm']==arm];out[arm]={}
  for k in ['joint']+list(n[0]['hits']):
   pairs=[(x[k] if k=='joint' else x['hits'][k],y[k] if k=='joint' else y['hits'][k]) for x,y in zip(n,v)];pairs=[(x,y) for x,y in pairs if x is not None and y is not None];d=np.array([int(x)-int(y) for x,y in pairs]);count=len(d);mean=float(d.mean());se=float(d.std(ddof=1)/math.sqrt(count));pos=int(sum(d>0));neg=int(sum(d<0));p=float(2*t.sf(abs(mean/se),count-1)) if se else (0. if mean else 1.);ci=[mean-t.ppf(.975,count-1)*se,mean+t.ppf(.975,count-1)*se] if se else [mean,mean];out[arm][k]={'n':count,'mean':mean,'ci95':ci,'paired_t_p':p,'sign_p':float(binomtest(pos,pos+neg,.5).pvalue) if pos+neg else 1.,'positive':pos,'negative':neg}
 return out
F=floor_tables(A);assert canon(F)==canon(floor_tables(B));save(P/'FLOOR_CONTRASTS.json',{'label':'supplemental paired floor contrasts; no frozen equivalence margins','contrasts':F,'rebuild_equal':True})
metrics=['S2','E8','occupancy_1_4','occupancy_5_8','late_minus_early'];labels=['S2','E8','occupancy 1–4','occupancy 5–8','late − early'];arms=['NAT','WSH','LSH','INDEP'];z=[]
z.append('''# K0 source-order equivalence v2 — step 569

**S2: ORDER_IRRELEVANT under the frozen TOST rule**, with an underpowered word-shuffle planning estimate. E8, early occupancy and late-minus-early are UNRESOLVED; occupancy 5–8 is ORDER_IRRELEVANT. The inheritance verdict is UNRESOLVED: NAT−INDEP is statistically strong but its mean is below the frozen 15-count threshold. No readable text appeared or was sought. These are synthetic model findings, not Eye fits or recovery-gate credit.

The 192 paired groups include 96 English and 96 Finnish cases. Each group shares its pinned book, trial and key across arms; NAT retains step 515’s TB3 source, WSH permutes normalized words and LSH permutes characters including spaces in both factory caches. Factory structural rejection can change the accepted plan between arms. INDEP retains factory positions 0–24 and replaces each later body independently with a random window in the same book; it breaks inherited post-opening edits, motifs and shared source. Therefore INDEP tests the combined factory inheritance mechanism, not copying alone in isolation. The opening remains shared.

## Arm summaries

Each interval below is a 95% percentile bootstrap interval for the median across groups, with 2,000 fixed-seed resamples. Occupancy rates use the actual opportunities in each lag band. Joint-floor counts use the six frozen floors. None of the median late-minus-early differences reaches the predeclared .03 rise criterion.

| Arm | S2 median [95% band] | E8 | Occupancy 1–4 | Occupancy 5–8 | Late − early | Joint floors |
|---|---:|---:|---:|---:|---:|---:|''')
for a in arms:
 r=T['arms'][a]
 def fmt(k):
  v=r[k];f='.1f' if k=='S2' else '.4f';return f"{v['median']:{f}} [{v['median_95_bootstrap'][0]:{f}}, {v['median_95_bootstrap'][1]:{f}}]"
 z.append('| '+a+' | '+' | '.join(fmt(k) for k in metrics)+f" | {r['joint_true']}/192 |")
z.append('''
The six per-floor counts and every median band are in [TABLES.json](../results/k0_source_order_equivalence_v2_20261030/TABLES.json); no joint status was unknown. The exact paired floor differences and their t and sign tests are supplemental, with no predeclared equivalence margin: [FLOOR_CONTRASTS.json](../results/k0_source_order_equivalence_v2_20261030/FLOOR_CONTRASTS.json).

## Paired comparisons

Entries give the NAT-minus-arm mean and its two-sided 95% paired t interval; p is the two-sided paired t test, sign is the exact two-sided sign test excluding ties, and TOST is the larger one-sided p. The TOST alpha is .05, corresponding to a 90% equivalence interval, so an ordinary 95% interval may slightly cross a margin while TOST passes. S2 uses ±8, E8 ±.03, and both individual occupancy rates and their difference use ±.015 (the latter choice was fixed before generation).''')
for k,label in zip(metrics,labels):
 z.append(f'\n**{label}: {T["verdicts"][k]}**\n\n| Contrast | Mean [95% CI] | t p | sign p | TOST p |\n|---|---:|---:|---:|---:|')
 for a in arms[1:]:
  v=T['contrasts'][a][k];z.append(f"| NAT−{a} | {v['mean']:.5f} [{v['ci95'][0]:.5f}, {v['ci95'][1]:.5f}] | {v['paired_t_p']:.4g} | {v['sign_p']:.4g} | {v['tost_p']:.4g} |")
z.append('''
The INDEP S2 mean is 14.36 [12.98, 15.75], p = 6.30×10⁻⁵⁰, but does not reach the ≥15 threshold; its TOST also fails, so neither inheritance verdict applies. The retained opening and independently sampled suffixes constrain interpretation.

## Power, controls and replay

The first 16 pairs were included in the main cohort. Their paired S2 SDs were 38.54 (WSH), 30.52 (LSH), and 10.69 (INDEP). Zero-effect TOST power at n=96 was .292, .635, and effectively 1.000; the frozen rule raised n to 192. At n=192 the corresponding powers were .778, .952, and effectively 1.000; WSH is **UNPOWERED** by the planned .8 criterion, with an estimated 80%-power margin of ±8.17 rather than changing the frozen ±8 margin. This planning caveat coexists with the observed TOST pass. See [POWER.json](../results/k0_source_order_equivalence_v2_20261030/POWER.json).

The independent scorer matched the first eight step 515 groups exactly; identity matched NAT after arm/seed metadata removal, and shuffled word and character multisets were exact. INDEP preserved all first 25 positions. Across all INDEP cases, exact cross-body runs of at least 16 characters covered 243 of 590,016 directional body-pair positions (.0412%); sampled same-book intervals had 41 overlapping positions. Thus zero inherited post-opening copying is enforced by construction, while chance text matches and accidental window overlap are small but nonzero. The run coverage includes all pairwise positions and can count a body position in multiple pairs. The single initial control had zero coverage and interval overlap. See [CONTROL.json](../results/k0_source_order_equivalence_v2_20261030/CONTROL.json).

The protocol was frozen at 07:17:29 UTC, before new generation. Controls, power, main and rebuild checkpoints completed at 07:18:30, 07:19:18, 07:25:44 and 07:32:25 UTC, respectively, on October 30, 2026. The rebuild used a previously empty directory and reproduced all 768 canonical score rows and frozen tables; supplemental floor contrasts also match. [FREEZE.json](../results/k0_source_order_equivalence_v2_20261030/FREEZE.json), [CHECKPOINT.json](../results/k0_source_order_equivalence_v2_20261030/CHECKPOINT.json), and [REPLAY.json](../results/k0_source_order_equivalence_v2_20261030/REPLAY.json) preserve the protocol and receipts. The run used one computational worker; temp, cache and bulk packets remain ignored in this repository. No private fixture, Eye input/hash/fit, game, saves, contact or external post was used.

NEXT: On fresh synthetic groups, isolate shared source from fork edits and motifs using a factorial intervention, with a prepowered inheritance threshold and matched opening geometry.
''')
Path('notes/K0_SOURCE_ORDER_EQUIVALENCE_V2_20261030.md').write_text('\n'.join(z))
Path('notes/pending/step569_IDEAS_ROWS.md').write_text('''# Step 569 Tier 1 rows

| Tier | Synthetic task | Result | Receipt |
|---|---|---|---|
| 1 | K0 source order versus inherited copying, 192 paired groups | S2 ORDER_IRRELEVANT by both frozen shuffle TOSTs (WSH pilot power .778); NAT−INDEP +14.36 [12.98, 15.75], inheritance verdict UNRESOLVED against ≥15 rule. | [Report](../K0_SOURCE_ORDER_EQUIVALENCE_V2_20261030.md) |
| 1 | K0 occupancy order and independent-source split | 5–8 occupancy ORDER_IRRELEVANT; early and late−early UNRESOLVED; no arm median rise ≥.03. | [Tables](../../results/k0_source_order_equivalence_v2_20261030/TABLES.json) |

Shuffling words or letters preserved S2 within the frozen equivalence margin, although the word-shuffle power estimate was slightly below the target. Removing shared post-opening factory material lowered S2 substantially, but the effect fell just short of the predeclared categorical threshold and no arm produced the specified occupancy rise.
''')
