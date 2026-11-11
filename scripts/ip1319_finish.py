"""Write only the IDPRIOR report and lane-owned pending ledger rows."""
from ip1319_common import *
def finish():
    clock('finish_before');audit=read(R/'AUDIT.json');assert audit['status']=='PASS'
    p=read(R/'POWER.json');d=read(R/'DECODE.json');assert d['complete']
    request=read(R/'REQUEST_STATUS.json') if (R/'REQUEST_STATUS.json').exists() else dict(requested=False,accepted=False,reason='Stage 2 success rule not met; conditional Stage 3 not admitted.')
    assert not d['success'] or request.get('accepted') or request.get('external_block'),'QUALIFYING_JOB_MUST_BE_ACCEPTED_OR_EXTERNAL_BLOCK_DOCUMENTED'
    dump('REQUEST_STATUS',request)
    if not d['success']:checkpoint('stage3_not_admitted',reason='Stage 2 success rule failed; no fresh cohort or request permitted.')
    powers=', '.join(f"{x['language'].upper()} {x['correct']}/10" for x in p['power'])
    rows=[]
    for x in d['rows']:
        s=x['start'];gap=0. if abs(x['objective_gap'])<1e-7 else x['objective_gap'];rows.append(f"|{x['tag']} / {x['k']}|{s['identities']}|{s['exact_rows']}/27|{x['characters']}/1027|{x['names']}/43|{gap:.2f}|{'Yes' if x['certificate'] else 'No'}|")
    table='\n'.join(rows)
    elapsed=clock('research_close');clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(v['free_bytes'] for v in clocks)/1024**3
    if d['success']:lead='The identity-limited start rescues the reused43-card English development case under the declared rule; the fresh long job was requested and accepted.'
    elif d['verdict']=='IDENTITY_BIAS_REAL_CAP_NOT_ENOUGH':lead='The identity bias is real but the generator-agnostic cap is not enough: only the one-identity ceiling rescues English. No long job is authorized by this pilot.'
    elif d['verdict']=='IDENTITY_COUNT_NOT_THE_CAUSE_UNDER_TESTED_STARTS':lead='Identity count is not the cause of the English plateau under the tested starts: neither the three-identity cap nor the one-identity ceiling rescues it. No long job was requested.'
    else:lead='The Stage 2 success rule failed, so no long job was requested.'
    readable=[x['tag'] for x in d['rows'] if x['certificate'] and x['characters']==1027]
    next_task='Collect and independently grade the accepted tctime43b_1319 fresh cohort after the queued run completes.' if request.get('accepted') else 'Test supplied true reset-card names on the failed 43-card English plant with 75% known to separate action-support errors from card-naming errors, keeping the legal move solver fixed.'
    if d['verdict']=='IDENTITY_BIAS_REAL_CAP_NOT_ENOUGH':next_task='Validate the one-identity start on fresh43-card English/Finnish development plants at75% known before another long-job admission test.'
    human_verdict='No rescue under either tested identity cap.' if d['verdict']=='IDENTITY_COUNT_NOT_THE_CAUSE_UNDER_TESTED_STARTS' else 'The true-count ceiling passes, but the generator-agnostic cap does not.' if d['verdict']=='IDENTITY_BIAS_REAL_CAP_NOT_ENOUGH' else d['verdict']
    report=f'''# IDPRIOR — step 1319, lane 3

**{lead}** The Eye statistic is sensitive to identity count in matched plants, but gives **no supported Eye count range**. No Eye key was fitted or readable Eye plaintext produced. Certified exact synthetic decodes: {', '.join(readable) or 'none'}. Owner-gate credit 0; this is reused development, not a fresh tracked-number row.

**Stage 0 PASS.** Rebuilt the 1283 legal rounder with only a unary identity-candidate penalty; assignment, legal candidate enumeration, tie handling, annealing and decode objective remain unchanged. Penalty 0 reproduces the saved 1315 English soft start exactly: **9 identities,13/27 exact action rows,32/43 names**. Both 43-card known-key native and independent push/pull round trips pass, 2,054 characters. With the true soft input and k=true count, both true keys are returned exactly. A nontrivial cap test reduces the saved start to≤3 identities. The prior doubles a uniform penalty until count≤k, then performs 12 fixed bisections; this can skip a count at tied thresholds. It constrains the start only, not later mutations.

**Stage 1: powered, empty matched range.** Before any Eye measurement, froze the negative count of same-glyph returns at gaps 4,7,…,40, deduplicating common reset-prefix histories. Pure +1 advance with readers 0,3,…,78 cannot return at these gaps unless a perturbation affects the tracked path. Used unchanged 1279 repaired-S3/T(q=.75) source construction, two pinned books/language, 10 paired sets/language at each total identity count 0/1/4/9 (**80 packets, 82,160 physical characters**). Same text, deck and nonidentity rows are paired; identity subsets are nested and shuffled. The strict 8/10-per-language rule passes **{powers}**. Count 0 alone unpins the mandatory practice row 0=identity, so lies outside that pinned submodel.

The one Eye evaluation has **138 forbidden-phase returns**. Central 90% return-count intervals at k=0/1/4/9 are EN **[56.35,100.55]/[53.70,100.85]/[48,82]/[45.05,77.20]**, FI **[54.90,89.70]/[51.70,87.35]/[41.80,84.85]/[37.70,76.25]**. None covers 138. This is a finite source/key-prior mismatch, not an identity estimate or cipher-family exclusion; source sensitivity and fact 51's weak phase remain. Fact 61 and the solver constraint line record no hard cap. With no interval upper end, the otherwise-undefined powered/empty case uses the disclosed generator-agnostic fallback **k=3**, not an Eye-derived prior.

**Stage 2: four inclusive 1,200 s calls, supplied readers, 766/1027 known.** Same 1315/1292 EN/FI development plants and matching base seeds; unchanged ≤120 s/480-iteration prefix proposal. All rounding/bisection time is charged inside the call. Seal each selected output before answer-based grading. Gap=true penalized objective−selected objective; failed selections are projections, not physical plaintexts.

|Call / cap|Start IDs|Start exact rows|Correct chars|Names|Objective gap|Certificate|
|---|---:|---:|---:|---:|---:|---|
{table}

Success requires ≥1/2 arm(a) EN outputs ≥1007 correct plus FI success, legal keys, exact independent nine-message re-encryption and certified residual equivalence. **{human_verdict}**. Exact-row counts and final identity counts are in DECODE.json. A failed cap/ceiling does not exclude every possible identity-aware solver or show that identity initialization never matters.

**Stage 3:** requested={'yes' if request.get('requested') else 'no'}, accepted={'yes' if request.get('accepted') else 'no'}. {request.get('reason','See REQUEST_STATUS.json for the accepted queue receipt.')} The running 1298 job/clone and other lane work were untouched.

Start **2026-11-11T13:37:57Z**; research close **{utc()}**, **{elapsed:.1f}s** charged awake of 10,800 s. Initial free disk 121.31 GiB; minimum recorded {minimum:.2f} GiB; launch floor 6 GiB. One numerical worker, all numerical threads 1, background native calls, every child timed and reaped. Independent prefix-event/physical replay, native score/certificate/start-cap replay and exact native-change audit pass. An initial missing `python` alias caused a compile bootstrap failure before source creation; corrected with the explicit venv path, preserving the failed-child receipt and documenting the replaced bootstrap log. The artifact guard also caught and corrected a missing task-local ignore file before staging; no bulk was committed. All task/cache/temp/bulk writes stay repository-local. No installs, private fixture, broad prohibited search, game/account/contact/process/settings actions or shared-ledger/map edits.

Compact receipts: `results/idprior_1319_20261111/`; ignored bulk and regeneration manifest: `generated/ip1319/`, `BULK_MANIFEST.json`. Lane 1 receives `notes/pending/step1319_IDEAS_ROWS.md`. Artifact-budget check and commit/push complete closeout.

NEXT: {next_task}
'''
    (ROOT/'notes/IDPRIOR_20261111.md').write_text(report)
    summary=f"The identity-count power pilot passes {powers}, but the Eye return count 138 lies outside every matched central 90% interval and supplies no count bound. The 43-card pilot yields no certified English output in three calls while Finnish is exact; no readable Eye text or fresh owner-gate credit is produced."
    pending=f'''# Step 1319 — IDPRIOR, lane3

{summary}

|Tier1 idea|Hypothesis / expected observation|Test and numerical result|Status|
|---|---|---|---|
|IDPRIOR phase returns|More identity rows reduce forbidden-phase same-glyph returns|80 matched 1279/T packets;1-vs9 strict ordering {powers}; Eye 138 outside all central 90% count intervals; empty supported grid|UNCLEAR: powered prior sensitivity, no Eye count fact|
|IDPRIOR43 start prior|Reducing identity-heavy starts rescues EN 75% known|Four 1,200 s dev calls; EN arm(a) certificates {sum(x['certificate'] for x in d['rows'] if x['language']=='en' and x['arm']=='a')}/2; ceiling {next(x['certificate'] for x in d['rows'] if x['tag']=='en_b1')}; FI {d['rows'][0]['certificate']}; {d['verdict']}|{'UNCLEAR: reused synthetic dev rescue; fresh gate pending' if d['success'] else 'NOTHING for this rescue; solver/model exclusion UNKNOWN'}|

[Report](../IDPRIOR_20261111.md); [power](../../results/idprior_1319_20261111/POWER.json); [decode](../../results/idprior_1319_20261111/DECODE.json); [audit](../../results/idprior_1319_20261111/AUDIT.json). No 83-card/Eye recovery authorization or tracked-number promotion follows.
'''
    (ROOT/'notes/pending/step1319_IDEAS_ROWS.md').write_text(pending)
    dump('CLOSE',dict(utc=utc(),charged_awake_seconds=elapsed,stage0='PASS',stage1_power=powers,eye_range=p['eye']['range'] if p['eye'] else None,stage2=d['verdict'],longjob_requested=request.get('requested',False),longjob_accepted=request.get('accepted',False),readable_synthetic=readable,readable_eye=False,owner_gate_credit=0))
    manifest=read(R/'BULK_MANIFEST.json');manifest['files']=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in p.parts for x in ('cache','tmp'))];manifest.update(final_hash_utc=utc(),audit_log_closed_before_final_hashes=True);dump('BULK_MANIFEST',manifest)
    checkpoint('closeout_docs')
if __name__=='__main__':finish()
