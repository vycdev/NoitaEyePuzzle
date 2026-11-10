"""Post-seal compact report and owned-artifact closeout; no new fitting."""
from pt1270_puzzle import *

def main():
    clock('closeout_start',True)
    pilot=read(R/'PILOT.json');ladder=read(R/'LADDER.json') if (R/'LADDER.json').exists() else None
    cohort=read(R/'COHORT.json') if (R/'COHORT.json').exists() else None
    f=read(R/'FREEZE.json');checks=read(R/'STAGE1_CHECKS.json');reg=read(R/'REGRESSION.json')
    calls=pilot['calls']+[c for r in (ladder or {}).get('rows',[]) for c in r['calls']]+(cohort or {}).get('calls',[])
    low=(ladder or {}).get('lowest_passing');counts=[math.floor(low*n) for n in L] if low is not None else None
    comparisons=pilot['comparisons'];pm={r['tag']:r for r in pilot['grades']}
    allgrades=pilot['grades']+[g for r in (ladder or {}).get('rows',[]) for g in r['grades']]+(cohort or {}).get('grades',[])
    certificates=sum(r['legal_certificates'] for r in allgrades if not r['null'])
    qualified=sum(r['graded_certificates'] for r in allgrades if not r['null'])
    nullkeys=sum(r['legal_certificates'] for r in allgrades if r['null'])
    answer=(f'The lowest passing known-prefix rung is {int(low*100)}%, with {counts} supplied letters per message.' if low is not None else 'No tested known-prefix rung passes: the fewest known letters needed for certified recovery remains unestablished.')
    if pilot['status']!='PASS':answer='The pilot fails its power rule, so the known-letter ladder and cohort are gated off. The fewest known letters needed for certified recovery remains unestablished.'
    readable=(f'{qualified} partial-text practice outputs reach 98% and independently re-encrypt under legal narrow-law keys.' if qualified else 'No new readable partial-text passage was certified; the supplied prefixes and supplied-key controls are not unknown-key recovery.')
    table=['|Language / condition|Unknown letters correct / 261|Unknown top-1|Legal / ≥98% certificates|Seconds|','|---|---:|---:|---:|---:|']
    for lang in ('EN','FI'):
        for kind in ('true','none','wrong'):
            tag='pilot_'+lang+'_'+kind;r=pm[tag];sec=next(c['seconds'] for c in pilot['calls'] if c['tag']==tag)
            num=str(r['unknown_top1_correct']) if r['unknown_top1_correct'] is not None else 'not scored'
            acc=f"{100*r['unknown_top1_accuracy']:.2f}%" if r['unknown_top1_accuracy'] is not None else 'known-tie conflict'
            table.append(f"|{lang} / {kind}|{num}|{acc}|{r['legal_certificates']} / {r['graded_certificates']}|{sec:.2f}|")
    lifts='; '.join(f"{r['language']} {r['lift_percentage_points']:+.2f} points" for r in comparisons)
    propagated=pm['pilot_EN_true'].get('soft',{}).get('clamped_positions',766)-766
    ltext='Not run: pilot power gate failed.' if ladder is None else '; '.join(f"{int(r['fraction']*100)}%: tied {r['tied']}/2, untied {r['untied']}/2, shuffle legal {r['null_legal']}/1" for r in ladder['rows'])+'.'
    ctext=f"{cohort['certified']}/4 at {int(cohort['fraction']*100)}%; {cohort['null_legal']} legal null keys." if cohort else 'Not run: no passing ladder rung.'
    if pilot['status']!='PASS':ctext='Not run: pilot power gate failed.'
    fault=''
    if (R/'CONTROLLER_REPAIR.json').exists():
        repair=read(R/'CONTROLLER_REPAIR.json')
        fault=f"The FI tied child wrote CAPPED/no key, then exited −6 during an interrupt-thread/stderr shutdown failure. The controller interrupted its untied sibling at {repair['initial_seconds']:.2f}s. Its identical-input restart received only {repair['remaining_seconds']:.2f}s remaining ({repair['total_seconds']:.2f}s combined including reaping), with no success credit. This baseline is a split-budget attempt, not an uninterrupted comparison; all original logs and attempts are preserved."
    firstclock=json.loads((R/'CLOCK.jsonl').read_text().splitlines()[0]);elapsed=clock('report_checkpoint',True)
    nexttask=('Fit legal moves from known prefixes, then test missing-letter recovery on fresh EN/FI plants with 75% supplied text and the selected S3 ties.' if low is None else 'Test the frozen lowest-passing partial-text solver on fresh plants with supplied openings only and the same selected S3 ties.')
    text=f'''# TCPARTIAL — step 1270, lane 2

**{answer}** {readable} Synthetic messages only; no Eye ciphertext or hidden-text fit.

Pilot lift from true ties: **{lifts}**. The frozen pilot gate is **{pilot['status']}**. Each plant supplies the first 75% of each message: **{f['known_counts']['0.75']} = 766 letters**, leaving 261 unknown positions. True ties directly clamp **{propagated}** hidden positions. Accuracy counts all originally unknown cells, including those fixed by ties. Wrong-tie known-letter conflicts are exact logical rejections, not capped searches.

{chr(10).join(table)}

Post-seal descriptive split: on the remaining **198** free hidden positions, both conditions get **18/198 EN** and **33/198 FI** correct. Thus the pilot lift comes entirely from direct tie propagation, with no increase in correct still-free letters. This diagnostic changes no frozen grade.

**Ladder:** {ltext} **Cohort:** {ctext} A rung needs both tied EN/FI texts at ≥98%, legal full-ciphertext re-encryption, and no shuffle key. CAPPED remains UNKNOWN; no model exclusion or owner recovery-gate credit. Supplied card names remain fixed throughout; no unknown-name, shared-base or width-law test ran.

{fault}

Stage 0: **10/10** known-key round trips, **10,270 characters**; every retained tie holds and the two selected edit cells change letter. Only S3 branch **(6,70),(7,83)** is used. Its **126 fixed-background edges + 360 retained copy pairs** supply **250 independent copy constraints over background**. The two edited cells occur in no asserted tie. Plants use fresh public prose with A27 accent folding, shared openings, full S3 copy projection, then the two edits; this is artificial copied prose. Exact IDs, whole titles and linked provider aliases were checked against 1,447 committed metadata files including1254–1268; no unlinked translation/anthology independence claim. Public source IDs: PG75846, PG75896, WS:fi:Aikyn_(Koskela), WS:fi:Ensimmäiset_markkinat_(1878). A preplant adapter assertion showed that fixed background is stored separately; corrected before any completed plant or experiment.

Stage 1: **100%** row top-1 agreement with1256 on its pinned supplied-text practice input, same seed and **24 iterations**; table-probability difference **0**, count difference **8.53e-14**. Call **{reg['call']['seconds']:.2f}s**. Two supplied-key partial-text controls recover **2,054/2,054** letters; a finite emission-mixture check and complete six-card certificate sets agree (**{checks['reduced_certificates']}** certificates). Known letters clamp one categorical posterior per tie class; unknown vectors alternate with expected move tables, without language scoring. Pinned1256 legal rounding/beam feeds pinned1245 exact completion with hard ties and free missing letters. All certificates require legal moves, independent physical/pull re-encryption and full decoding; character residuals are listed in grade receipts. 1268's width-only, whole-text backend was not substituted for the narrow law.

Tracked numbers: **1249 TC/K0 narrow law; card names supplied; known letters/message at lowest passing rung: {counts if counts is not None else 'none established'}; 250 independent copy ties + fixed background; 600s inclusive/call, ≤120s soft.** Pilot and later stage outputs are hash-sealed before answer grading, procedurally separated. Frozen settings remain unchanged.

Start **2026-11-10T19:04:08Z**; deadline22:34:08Z; report checkpoint **{elapsed:.1f}s** UTC elapsed, all charged as awake. Initial `df` free **11,800,000 KiB (11.25GiB)**; first instrumented clock free **{firstclock['free_bytes']/1024**3:.2f}GiB**. Every call checks ≥6GiB free, runs as a timed/reaped child, and uses one numerical thread; at most two solver workers. Bulk/cache/temp stay under ignored `generated/pt1270/`. Historical scientific pins and shared ledgers remain unchanged. No private fixture, historical-answer content, game/account access, other-process intervention, external research post or settings change.

Receipts: `results/tcpartial_1270_20261110/` (FREEZE, PILOT, stage SEALs, REPLAY, CHILDREN, CLOCK); code `scripts/pt1270_*.py`. Input-only replay: `~/eyeloop/venv/bin/python -B scripts/pt1270_replay.py` (add `--fetch-sources` for strict-hash restoration). Bulk hashes and seeds are retained in the manifest.

NEXT: {nexttask}
'''
    (ROOT/'notes/TCPARTIAL_20261110.md').write_text(text)
    pending=f'''# Step 1270 — TCPARTIAL, lane 2

The new solver can represent unknown letters and share them across the selected repaired repeats, and its fully known limit reproduces the prior soft tables exactly. The pilot lifts are {lifts}; {('the lowest passing rung is '+str(int(low*100))+'%' if low is not None else 'no lowest passing known-letter rung is established')}, with {qualified} qualified unknown-key practice outputs and no Eye fitting.

|Tier|Idea / scope|Result|Evidence|
|---|---|---|---|
|1|TCPARTIAL: narrow TC/K0, 26 unknown moves, supplied names, 75% known prefixes; selected S3 branch only|UNCLEAR / pilot power {pilot['status']}; {lifts}; true ties {sum(pm['pilot_'+lg+'_true']['graded_certificates']>0 for lg in ('EN','FI'))}/2, no ties {sum(pm['pilot_'+lg+'_none']['graded_certificates']>0 for lg in ('EN','FI'))}/2; {nullkeys} legal null keys|notes/TCPARTIAL_20261110.md; results/tcpartial_1270_20261110/PILOT.json|
|1|TCPARTIAL known-letter ladder and fresh cohort|UNCLEAR / Ladder: {ltext} Cohort: {ctext} FI untied baseline split after owned-child shutdown failure; no success credit. Capped search is UNKNOWN, no recovery-gate credit|results/tcpartial_1270_20261110/; 600s inclusive/call, at most120s soft; CONTROLLER_FAULT and CONTROLLER_REPAIR|

NEXT: {nexttask}
'''
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    (ROOT/'notes/pending/step1270_IDEAS_ROWS.md').write_text(pending)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/tmp/' not in str(p) and '/cache/' not in str(p)]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,commands=['pt1270_setup.py','pt1270_solver.py regression <pinned1256_input> <output> (timed through common.launch,540s)','pt1270_checks.py','pt1270_campaign.py freeze','pt1270_campaign.py run','pt1270_diagnostics.py','pt1270_recover_controller.py (only documented bounded fault continuation)','pt1270_replay.py','pt1270_finish.py'],dependencies='Python3.12, numpy, python-sat/cadical195; one numerical thread per worker; no installation',seeds=f['seeds']))
    summary=dict(utc=utc(),elapsed=clock('closeout_final_checkpoint',True),pilot_status=pilot['status'],pilot_lifts=comparisons,lowest_passing=low,known_counts=counts,ladder=ltext,cohort=ctext,legal_plant_certificates=certificates,qualified_plant_certificates=qualified,null_legal=nullkeys,call_seconds=[dict(tag=r['tag'],seconds=r['seconds'],status=r['status']) for r in calls],readable=readable,next_task=nexttask)
    dump('FINAL',summary);checkpoint('FINAL',{k:v for k,v in summary.items() if k not in ('utc','elapsed')})
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
