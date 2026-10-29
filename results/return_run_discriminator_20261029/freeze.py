"""Step164 definition freeze; deliberately computes no synthetic run statistics."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import time

OUT = Path(__file__).resolve().parent
START = '2026-10-29T15:17:41+00:00'

def save(name, obj):
    (OUT/name).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')

def main():
    now = dt.datetime.now(dt.timezone.utc)
    save('START.json', dict(start_utc=START, cap_seconds=12600,
        monotonic_anchor=time.monotonic(), anchor_elapsed=(now-dt.datetime.fromisoformat(START)).total_seconds(),
        clock='UTC elapsed conservatively charged as awake; monotonic anchored at initial receipt; no sleep/power audit'))
    p = dict(task=164, frozen_utc=now.isoformat(), start_utc=START, cap_seconds=12600,
        ownership=['results/return_run_discriminator_20261029/', 'notes/RETURN_RUN_DISCRIMINATOR_20261029.md', 'notes/pending/step164_IDEAS_ROWS.md'],
        statistics={
          'Lmax':'Maximum length of a contiguous equality run in any of the 36 pair vectors, restricted to lags1..64.',
          'N4':'Number of maximal within-window equality runs of length at least4, summed over all pairs.',
          'N8':'Number of maximal within-window equality runs of length at least8, summed over all pairs.',
          'RF':'Sum of lengths of maximal runs of length>=2 divided by all equalities at lags1..64. Undefined if no returns; excluded and reported.'},
        conventions='Step155 counter.py: nonempty common prefix, d first mismatch, lag1=d+1. Missing opportunities break a run, no padding or extension beyond lag64, maximal means maximal inside the analysis window. No cross-pair joining. S2 counts lags1..32.',
        eye='Only results/lag_shape_redteam_20261029/EYE_PAIR_TABLE.json. Assert36pairs, E1/W1 first mismatch24 and maximal run lags12..24 length13, and published 5-bin totals. Any mismatch STOP. Full and fixed E1/W1 deletion, identical deletion for synthetic packets.',
        pilot=dict(selection='First32 file-order TB3 confirmation packets versus first32 saved Q4 noncontrol packets from the largest available saved confirmation/screen/pilot cohort (priority confirm,screen,pilot). Fallback TB3 versus first32 O3 confirmation packets only if Q4 fails.',
          test='99999 independent random label permutations of pooled midrank sums, two-sided absolute centered rank sum, ties inclusive, add-one. Four statistics retained if any unadjusted permutation p<.01, as requested. Undefined values omitted with n reported.',
          seeds={'Q4':164000001,'O3':164000002}, gate='Both comparisons fail => TOO WEAK and STOP subsequent stages. Pilot reused in saved census; not fresh validation.'),
        census=dict(cohorts=['TB3','TB6','141','O3','O1','UR','Hb','TC','Q4','TS4'],
          selection='Same cohorts/selectors as155:121 TB3/TB6 confirmation;141 independent confirmation;124 O3/O1 confirmation;119 Hb w1.6 confirmation;126 TC level3 confirmation;101 UR confirmation. Q4/TS4 largest saved noncontrol confirm/screen cohort with n>=128, priority confirm then screen. Never pool stages. If unavailable regenerate128 using148 unchanged worker/encoder with trial namespace164000000 (Q4 offset0, TS4 offset10000), balanced nine-book residues.',
          modes=['all','S2_40_100'], deletion=['full','without_E1W1'],
          filter='S2 recomputed after the same pair deletion, inclusive[40,100].',
          rank='Inclusive add-one lower=(1+#synthetic<=Eye)/(n+1), upper=(1+#synthetic>=Eye)/(n+1); two-sided p=min(1,2*min(lower,upper)); empty/undefined p=1.',
          correction='Holm over exactly the four frozen statistics within each cohort x mode x deletion reading. Central98 exclusion if adjusted two-sided p<=.02. Report both modes separately; overall RUN-EXCLUDED only if at least one common mode rejects in both full and without_E1W1. Modes/cohorts are separate references, not pooled evidence. Also supply a global160-test Holm sensitivity.',
          resolution='At n256 smallest two-sided add-one p2/257 times4=.0311284>.02: no Holm4 exclusion possible. At n128 minimum8/129=.0620155. Do not extrapolate empirical tails or generate extra cases to change resolution.',
          run13='Rate of some pair containing a run>=13, all36pairs and all64lags; also dropped reading and S2-conditioned rates. This handles pair/window selection within this frozen summary, not selection across all research statistics.'),
        support=dict(gate='Before TB3 support analysis,16 fresh synthetic pairs, forced single transposition Delta (k2),4096 shared emissions each, independent uniform83 read sites, identity shared action; seed164000016. Physical decks must agree exactly with reader-outside-support, support constant2; all16 have at least one13run, pooled mean within5 binomial SE of81/83 and 13-window rate within5 disjoint-block SE of(81/83)^13. Failed control STOP support stage, no replacement.',
          analysis='Saved TB3 only, every pair and every maximal run>=4 in lags1..64. Reconstruct physical decks before emission, record k at run start, number of differing-source positions within run, all support sizes, and k immediately after first fork. Check all shared-token equalities iff reader avoids support, and general two-reader condition at all positions.',
          law='Under independent globally remixed read/support orientations P(L consecutive shared equalities|k)=(1-k/83)^L. This is a conditional relaxation, not the fixed-key source law or an Eye support estimate. Largest integer k with probability13>=.05; count saved after-fork and run-start supports at/below bound.',
          exact_path='For a fixed shared-letter path q0..q(L-1), transport each reader back to start support under successive common actions. If h distinct start-sites are visited, exactly binom(83-h,k) of binom(83,k) uniform initial support sets avoid the entire path. Give h and integer counts per shared run. Actual saved support is fixed and source/key dependent; its deterministic path has weight0or1, not this uniform-support prior. Runs with differing letters use full Delta_next=Ua^-1 Delta Ub and cannot use shared-support formula.',
          censoring='Runs clipped at lag1/64 are reported as clipped. Run-start-selected lengths are length biased; compare descriptively, no independent goodness-of-fit p or universal support inference.'),
        verdict='Pilot failure TOO WEAK. Otherwise DISCRIMINATOR if >=1 excluded and>=1 survivor; ALL-EXCLUDED if all excluded; otherwise NON-DISCRIMINATING. No readable text sought, no decode/fit/recovery-gate credit.',
        resources='One serial worker and numerical thread1. All task writes/temp/cache in own repository. Source clones read-only. No raw Eye, private fixture, scratch traversal, external research post, game, system/settings or other-process access.')
    save('PROTOCOL.json', p)
    (OUT/'PROTOCOL.sha256').write_text(hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()+'\n')
    record=dict(stage='stage0 definition freeze checkpoint', utc=now.isoformat(), charged_awake_seconds=(now-dt.datetime.fromisoformat(START)).total_seconds())
    (OUT/'CLOCK.jsonl').write_text(json.dumps(record)+'\n')
    print(json.dumps(record))

if __name__ == '__main__': main()
