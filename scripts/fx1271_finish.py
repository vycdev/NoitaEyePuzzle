"""Compact FIXEDPTS1271 receipts and the requested solver-lane hand-off."""
from fx1271_common import *
import csv

def run():
    clock('stage4_before');pilot=read(R/'PILOT.json');main=read(R/'MAIN.json');assert read(R/'REPLAY.json')['passed']
    assert not pilot['passed'] and main['status']=='STOPPED_UNPOWERED'
    rows=read(R/'BRANCHES.json')['rows'];fmt=lambda v:f"{v['min']:.6f} / {v['median']:.6f} / {v['max']:.6f}"
    table='\n'.join('|'+r['tag']+' / '+r['variant']+'|'+str(r['branches'])+'|'+fmt(r['ranges']['fixed_per_nonzero_run'])+'|'+fmt(r['ranges']['nonzero_fixed_arrows'])+'|' for r in rows)
    carriers=[]
    for branch in read(R/'SELECTED.json')['rows']:
        if branch['trim']:continue
        for r in branch['carriers']:
            direct=r['direct_fixed_positions'];dist={}
            for name in ('window_end','opening_end','edit_cell'):
                vv=[v['distances'][name] for v in direct if v['distances'][name] is not None]
                dist[name+'_min']=min(vv) if vv else None;dist[name+'_max']=max(vv) if vv else None
            carriers.append(dict(tag=branch['tag'],**r['geometry'],move_product_length=r['move_product_length'],fixed_arrows=json.dumps(r['fixed_arrows']),**dist))
    with (R/'CARRIERS.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(carriers[0]));w.writeheader();w.writerows(carriers)
    nxt='Build and validate a fixed-point test conditioned on background ciphertext masks, with runs matched by move product length, on fresh synthetic plants.'
    report=f'''# FIXEDPTS — step1271, lane3

**No width ceiling: the fixed-point lean survives branch and boundary checks, but the required power pilot fails.** W8 stand-ins reach raw p<0.0017 in **0/10 English and 0/10 Finnish** cases (required6/10 in each). The frozen rule stops the main: **0 main packets, no C0nd/W16/W12 rejection, corrected Eye p=N/A in both languages**. Hand-off to lanes1–2: **no ceiling; fixed-point lean only**. No readable Eye text appeared; no Eye decoder, key fit or recovery gate ran.

The selected S3 value reproduces exactly: **16/33=0.484848**, closed_cycles=**3004** (2988 zero-product fixed loops plus16 nonzero-product fixed arrows). Every one of940 S3 optima has16 nonzero fixed arrows. The finished, read-only U job contains all6216 certified three-cell optima, including the original5000. Full closures were rebuilt for every branch and trim; entries below are **min / median / max**, with no branch sampling.

| Layout / variant | Branches | Fixed arrows per nonzero run | Nonzero fixed arrows |
|---|---:|---|---|
{table}

Trim1/2 removes one/two aligned positions from **each original candidate-window end**, retains the fixed background and physical edits, then rebuilds the entire source/chart closure. The selected S3 trims both give16/30=0.533333. Selected-repair leave-one-window-out ranges are S3 **0.454545–0.555556**,15–16 arrows; U **0.209945–0.256757**,38–39 arrows. These leave-one-out ranges concern the selected repair in each layout, not all repair/window combinations. No single candidate window carries the S3 count, and trimming removes none of its16 arrows. [All branch ranges](../results/fixedpts_1271_20261110/BRANCHES.json), [selected leave-one-out](../results/fixedpts_1271_20261110/SELECTED_LOO_S3.json).

The four selected S3 carriers are E1:28→W1:28 (aligned length4, move-product n=8,4 arrows), E1:36→W1:36 (13,n=24,10), E1:52→E2:64 (25,n=68,1), and E4:64→W4:67 (6,n=91,1). All fixed arrows have direct aligned observations. Their minimum fixed-site distances to (window end/common-opening end/edit cell) are respectively **(0,4,N/A), (4,12,N/A), (4,39,N/A), (1,46,4)**. Distances use same-body physical coordinates, last included window cells and the first cell after the common opening; N/A means neither body has an edit. All selected U carriers and per-position detail are in [CARRIERS.csv](../results/fixedpts_1271_20261110/CARRIERS.csv) and [SELECTED.json](../results/fixedpts_1271_20261110/SELECTED.json). **Fourteen S3 arrows belong to retained fixed-background runs**: trimming does not test selection of those ciphertext masks.

Before controls, [PROTOCOL](../results/fixedpts_1271_20261110/PROTOCOL.json) froze the untrimmed primary, upper plus-one tail including ties, Bonferroni6 (C0nd/W16/W12×EN/FI), and rejection only below corrected.01 in both languages; W8/L1249 placements were descriptive. The pilot uses2048 fresh C0nd references/language, then10 held-out W8 and10 L1249 stand-ins/language: **4136 packets** total.

| Pilot | EN | FI |
|---|---:|---:|
| C0nd reference central95% |[0.060606,0.363636]|[0.060606,0.333333]|
| W8 stand-ins below raw.0017 |0/10|0/10|
| L1249 descriptive stand-ins below raw.0017 |0/10|5/10|

This is observed lack of separation, not1269's p-resolution error: raw1/2049=.000488 is attainable. W8's smallest stand-in p is.005368 EN/.009273 FI. Stage3, including branch-extreme Eye placements, is forbidden by the mandatory pilot stop; neither null acceptance nor a physical-key certificate follows. [Pilot table](../results/fixedpts_1271_20261110/PILOT.json), [main stop](../results/fixedpts_1271_20261110/MAIN.json).

Controls retain exactly1269's A27 prose projection, two different-letter edits,1262 key priors, random reset names, readers3a and all729 no-double conditions. Fresh works: [Hearts of Oak, PG75979](https://www.gutenberg.org/ebooks/75979), [Recollections of a chaperon, PG75982](https://www.gutenberg.org/ebooks/75982), [Ginevra](https://fi.wikisource.org/wiki/Ginevra), [Gunnel](https://fi.wikisource.org/wiki/Gunnel). Alias checks cover1605 prior source/reservation records, including1264/1269, and pass again immediately before controls. These are source/key-prior measurements on candidate copies, with no source authentication, full-family exclusion or hard perturbation-T cut; fact39 is unchanged.

Pinned1269/e861f1100,1267/6c56d1b48 and1251/e993ae0e5 reproduce both selected branches and all10 historical known-key plants/1430 maps. The faster task-local mode0 census matches180 pinned branch/trim checks plus10 synthetic known-key checks. Independent exact-fraction replay verifies all21468 branch/trim records,4136 scalar controls and40 pilot p-values;36 new control packets also receive full physical/map replay. All elapsed UTC is charged from **2026-11-10T19:15:12Z**, within9000s; every batch records free disk and runs as a timed, reaped child, at most two workers. Bulk stays under generated/fx1271; no long job or other-lane file edit. Only the requested fact42 and solver-lane line edit EYE_FACTS; IDEAS/README/AGENTS/map remain untouched. Three early owned bytecode caches were moved from scripts/__pycache__ into task cache; scientific outputs are unaffected. [Reproduction](../results/fixedpts_1271_20261110/REPRODUCE.md).

NEXT: {nxt}
'''
    (ROOT/'notes/FIXEDPTS_20261110.md').write_text(report)
    pending=f'''FIXEDPTS1271 finds16 nonzero fixed arrows in every one of940 S3 repairs, with raw fixed-per-run0.470588–0.484848 and all16 retained by trim1/2; all6216 U optima give0.202186–0.220994 with37–40 arrows. The4136-packet fresh-prose pilot fails with W8 EN0/10 and FI0/10 at raw p<.0017, so the main stops, no law is rejected, lanes1–2 receive no ceiling, and no readable Eye text or decoder/key fit appears.

| Tier | Step | Idea / decode attempt served | Result | Control and limit | Evidence |
|---|---|---|---|---|---|
|1|1271|Exact branch/boundary robustness of repaired-copy fixed arrows for lanes1–2|All940 S3 and6216 U optima; S3 raw0.470588/0.470588/0.484848, fixed16/16/16; trim1/2 both0.516129–0.571429, all16 arrows retained; selected leave-one-window-out0.454545–0.555556|Pinned1269/1267/1251; historical10plants1430maps exact;180 fast-oracle branch/trim comparisons plus10 synthetic plants;14 S3 arrows are fixed-background mask runs, candidate copies not authenticated|notes/FIXEDPTS_20261110.md; results/fixedpts_1271_20261110/BRANCHES.json; SELECTED.json; CARRIERS.csv|
|1|1271|One-sided fixed-point test of C0nd/W16/W12, serving the leading-family width ceiling|UNPOWERED: W8 heldout EN0/10,FI0/10, required6/10 each; main0, Eye p/corrected p N/A; no ceiling; fixed-point lean only|2048 C0nd references per language plus10 W8/10 L1249 each:4136 packets, two fresh alias-checked works/language; exact1269 source/edit and1262 key priors; upper plus-one, Bonferroni6, corrected<.01 both languages; L1249 EN0/FI5 descriptive, no rule change|results/fixedpts_1271_20261110/PROTOCOL.json; PILOT.json; MAIN.json; REPLAY.json|

NEXT: {nxt}
'''
    (ROOT/'notes/pending/step1271_IDEAS_ROWS.md').write_text(pending)
    write(R/'SUMMARY.json',dict(answer='no ceiling; fixed-point lean only',branches=[{k:r[k] for k in ('tag','variant','branches','ranges')} for r in rows],pilot_passed=False,W8_successes=dict(en=0,fi=0),main_packets=0,rejected=[],corrected_p=dict(en=None,fi=None),readable_eye_text=False,eye_key_fits=0,eye_decoder_calls=0,recovery_gate_credit=0,next=nxt))
    clock('stage4_checkpoint',report_words=len(report.split()),main_status=main['status'])
if __name__=='__main__':run()
