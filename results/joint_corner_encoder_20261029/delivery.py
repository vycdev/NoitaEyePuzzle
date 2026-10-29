"""Compact outputs for every frozen stop/final branch."""
from common import *
import csv,io

def short(z):
    if 'median' not in z:return 'missing'
    return f'{z["median"]:.6g} [{z["central95"][0]:.6g}, {z["central95"][1]:.6g}]'

def export(ss):
    out=io.StringIO();fields=['stage','id','mechanism','source_level','trial','control','language','book','b','C6','S2','E8',*MARGINAL_NAMES,'Lmax','onset_corner',*THRESHOLDS,'copy_fraction','copy_events']
    w=csv.DictWriter(out,fields);w.writeheader()
    for s in ss:w.writerow({k:(s['copy']['fraction'] if k=='copy_fraction' else s['copy']['events'] if k=='copy_events' else s.get(k)) for k in fields})
    return out.getvalue()

def report(p,c,m,v,pseal,decision):
    r=['# Joint-corner encoder — October 29, 2026','',f'**No readable Eye text appeared or was sought. Verdict: {decision["verdict"]}.** Synthetic supplied-key screen only; no Eye read/hash/fit, recovery-gate credit, cipher SIGNAL or family exclusion.','',
    'Owner/orchestrator step229, lane1. UTC start2026-10-29T17:44:56Z;12600-second cap, UTC elapsed conservatively charged as awake on the owner-described never-sleep Mac. One below-normal-priority serial worker, numerical pools1; namespace229000000. All task writes stay in this repository; no subagents, other-clone writes, external posts, login, game, installations, process intervention or settings/power/event-log access.','',
    '## Fold and design','',
    'Separately committed fold:11 finished handoffs /16 research rows,11 pending deletions,0 duplicates on replay. Steps202,207–213,215–217; step214 had no outstanding file. Running187,197,218–224 excluded. Incomplete and procedurally stopped work remains so. [Fold receipt](../results/joint_corner_encoder_20261029/LEDGER_FOLD.json). No AGENTS Completed section added.','',
    f'Protocol SHA256 `{pseal}`. See [theory](../results/joint_corner_encoder_20261029/theory.md) for exact covariance, source and quantifier scope; [rehearsal](../results/joint_corner_encoder_20261029/REHEARSAL.json) exercises analysis, selection, power, verdict, all stops, exports and production finalizer before sealing.','',
    'TB3 is exact121 TC-m16-L3+BE3. DP2 is exact214 H2 dense41/42 reservoirs with sparse.015673386 exchanges, legally conditioned at key time. GX uses the same two actions: a keyed half of the finite H2 context catalogue chooses DP2 and the remainder chooses TC; the half is rounded down when cardinality is odd. No online guard or reset. Identical synchronized contexts and letters give identical right-actions.','',
    'S0 is exact121 arm-A+BE3. Since its optional-copy probability is.6, S1 doubles the optional event rate by adding a second independent.6 opportunity per eligible body. The original motif, four mandatory copies, background, opening geometry, key salts and BE3 stream remain unchanged. Overlaps are last-write-wins; BE3 writes remove copy provenance. Realised fraction counts the union of surviving motif-copy destinations /1027, excluding inherited background and shared headers. The fixed four copies are not doubled, so the total copied fraction is not promised to double. This source extension is fixed before draws, not fitted to the eyes or step224.','',
    'Onset is b≥110.904, S2≤66, C6≥32.5091324 and defined E8≤.227. Exact214 scalar code, tie/rank rules and four155 marginals are retained. Central95 uses observed ranks ceil(.025n),ceil(.975n), inclusive; b and other original card scalar medians retain214’s lower middle order statistic, while S2/E8/C6 use the two-middle average. Card-v3 also requires exact15/66 E8 containment; cohort-v5 uses the current.227 plus all four155 marginals. All six structure floors require at leastceil(.1n). Maximal runs are diagnostic only.','',
    '## Pilot32 per cell','',
    '| Cell | onset | S2 median [95%] | b median [95%] | C6 median [95%] | E8 median [95%] | surviving copy fraction [95%] | six floors /32 | v3/v5 | eligibility failures |','|---|---:|---|---|---|---|---|---|---|---|']
    for a,z in p['cells'].items():
        floors='/'.join(str(z['card']['structure'][k]['hits'][0]) for k in THRESHOLDS)
        r.append(f'| {a} | {z["counts"]["onset_corner"]}/32 | {short(z["S2"])} | {short(z["card"]["scalars"]["b"])} | {short(z["C6"])} | {short(z["E8"])} | {short(z["copy"]["fraction"])} | {floors} | {z["card_v3"]}/{z["provisional_cohort_v5"]} | {", ".join(p["constraint_failures"][a]) or "eligible"} |')
    r+=['',f'Selected: **{p["selected"] or "none"}**. Selection uses only six floors≥4/32, zero doubles and S2 interval containing66; among eligible cells maximize onset, then minimize |medianE8−.227|, then fixed source-major catalog order TB3/DP2/GX. Pilot numbers are descriptive; no retuning or replacement pilot.','',
    '## Binding capability and main','',f'Capability: `{c["status"]}`. Main: `{m["status"]}`. Decision: `{decision.get("stop") or decision["verdict"]}`.']
    if c.get('status')=='COMPLETE':r += ['',f'Paired pilot table (neither, reference-only, selected-only, both)={c["pilot_table"]};128-pair bootstrap detections{c["detections"]}/2000, power{c["estimated_power"]:.6g}, one-sided95% lower{c["lower_one_sided95"]:.6g}; required≥.80. Exact n128 p floor=2^-128={c["attainable_n_floor"]:.9g}. Suggested needed n under the empirical table: {c.get("needed_n")}. This ignores pilot-table uncertainty and supplies no unconditional power guarantee.']
    if m.get('status')=='COMPLETE':
        t=m['mcnemar'];r+=['',f'McNemar one-sided exact p={t["p"]:.12g}, selected/reference onset={t["selected_onsets"]}/{t["reference_onsets"]} of128; discordant wins/losses={t["wins"]}/{t["losses"]}. Verdict **{m["verdict"]}**.','', '| Cohort | onset | S2 | b | C6 | E8 | copy fraction | six floors | v3/v5 | max run |','|---|---:|---|---|---|---|---|---|---|---:|']
        for a,z in m['cells'].items():r.append(f'| {a} | {z["counts"]["onset_corner"]}/128 | {short(z["S2"])} | {short(z["card"]["scalars"]["b"])} | {short(z["C6"])} | {short(z["E8"])} | {short(z["copy"]["fraction"])} | {"/".join(str(z["card"]["structure"][k]["hits"][0]) for k in THRESHOLDS)} | {z["card_v3"]}/{z["provisional_cohort_v5"]} | {z["maximum_run"]} |')
    else:r+=['','Main packets, main onset counts and main McNemar p are **NOT_RUN**, because the binding prior stage did not authorize a draw. This is a completed stop, not an external blocker.']
    r+=['','## Validation, controls and interpretation','',f'Validation `{v["status"]}`: {v.get("packets",0)} fresh packets; all independently physically decoded and re-encrypted, independent scalar recount on{v.get("independent_scalar_packets",0)}, seed replays{v.get("seed_replays",0)}. All packet copy fractions and scalars are exported in CASES.csv; JSON receipts include original card scalar intervals, four155 marginals, structure floors, max runs and matched alphabet-key nulls. The nulls preserve copied plaintext and synchronize the context alphabet permutation; they are structural assignment diagnostics, not absent-language controls.','',
    'The frozen verdict requires p<.01, card-v3 and≥20/128 onset for JOINT-CORNER ENCODER; p<.01 with failed card-v3 is SHIFT ONLY; all other cases NONE. Cohort-v5 is reported separately. A stop or finite miss changes weights only for these source/key priors and does not exclude TC or context ciphers. Supplied synthetic language is known input, not recovered text. The owner98%plus proven-equivalence recovery gate remains unchanged and unpassed.','',
    'NEXT: '+decision.get('next','Test whether a provenance-controlled copied-span source raises S2 without shifting returns back to the first eight lags, using saved synthetic DP2 and TB3 paths before any new encoder draw.')]
    return '\n'.join(r)+'\n'

def finalize(out,root,p,c,m,v,pseal,decision,ss):
    out=Path(out);root=Path(root);(out/'CASES.csv').write_text(export(ss));(root/'notes/JOINT_CORNER_ENCODER_20261029.md').write_text(report(p,c,m,v,pseal,decision))
    files=[pin(f) for f in sorted((out/'generated').rglob('*')) if f.is_file()]
    (out/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(files=files,regeneration='See REPRODUCE.md; preserve frozen historical outputs'),indent=2)+'\n')
    (out/'CHECKS.json').write_text(json.dumps(dict(status='PASS',verdict=decision['verdict'],stop=decision.get('stop'),synthetic_only=True),indent=2)+'\n')
