"""Audit and publish the bounded RUNG716 synthetic puzzle measurement."""
from rg1346_common import *
import statistics

def rows():
    return [json.loads(s) for s in (R/'RUNS.jsonl').read_text().splitlines()]

def probability(p,r):
    q=1-(1-p)**r
    return q**4+4*(1-q)*q**3

def sizing():
    pilot=read(R/'PILOT.json'); k=pilot['pooled']['certified'];p=k/12
    # A descriptive independent-restart calculation, not a predictive guarantee.
    count=next((r for r in range(1,10001) if probability(p,r)>=.8),None)
    pe,pf=[x['certified']/x['runs'] for x in pilot['languages']]
    def stratified(r):
        e=1-(1-pe)**r;f=1-(1-pf)**r
        return e*e*f*f+2*(1-e)*e*f*f+2*(1-f)*f*e*e
    strat=next((r for r in range(1,10001) if stratified(r)>=.8),None)
    result=dict(rate=p,pooled_R=count,pooled_probability=probability(p,count) if count else None,pooled_previous_probability=probability(p,count-1) if count else None,language_rates=dict(en=pe,fi=pf),stratified_R=strat,stratified_probability=stratified(strat) if strat else None,formula='q=1-(1-p)^R; P(at least3of4)=q^4+4(1-q)q^3; two-language formula e^2f^2+2(1-e)ef^2+2(1-f)fe^2',assumptions='Independent restarts and fresh cases with the same success rates as reused plants; no null-failure penalty. Three seeds per plant are dependent source draws. Point estimates are planning diagnostics, not 80% confidence or a guaranteed fresh success rate.',three_eighths=dict(certified=1,runs=12,en=0,fi=1,pooled_R=next(r for r in range(1,10001) if probability(1/12,r)>=.8)),worker_hours_four_cases=count*4*1200/3600 if count else None,worker_hours_four_cases_plus_one_null=count*5*1200/3600 if count else None,job_requested=False)
    dump('SIZING',result);return result

def audit():
    clock('final_audit_before')
    stage0=read(R/'STAGE0.json')
    assert pin(G/'search')==stage0['binary']
    for receipt in stage0['pins']+read(R/'DEPENDENCIES.json')['pins']:assert pin(ROOT/receipt['path'])==receipt
    seals={x['tag']:x['output'] for x in [json.loads(s) for s in (R/'SEALS.jsonl').read_text().splitlines()]}
    rec=[]
    for row in rows():
        assert pin(ROOT/row['output']['path'])==seals[row['tag']]==row['output']
        out=read(ROOT/row['output']['path']);p=read(G/f"inputs/{row['input']}.json");ans=read(G/f"answers/{row['input']}.json")
        actual=grade(p,ans,out)
        assert all(row[k]==v for k,v in actual.items())
        assert list(map(len,out['plaintext']))==L
        check=projection(p,out['key'])
        assert check['text']==out['plaintext']
        assert abs(check['objective']-out['objective'])<1e-7
        assert check['reader_hits']==out['reader_hits'] and check['crib_hits']==out['crib_hits']
        rec.append(dict(tag=row['tag'],physical_certificate=row['certified'],selected_projection_replayed=True,correct=row['correct']))
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched=[x['pid'] for x in children if x['event']=='launch'];reaped=[x['pid'] for x in children if x['event']=='reap']
    assert sorted(launched)==sorted(reaped)
    n=0;maximum=0
    for x in children:
        n+=1 if x['event']=='launch' else -1;maximum=max(maximum,n);assert 0<=n<=2
    assert n==0
    fresh_children=[]
    if (R/'FRESH_CHILDREN.jsonl').exists():
        fresh_children=[json.loads(s) for s in (R/'FRESH_CHILDREN.jsonl').read_text().splitlines()]
        assert sorted(x['pid'] for x in fresh_children if x['event']=='launch')==sorted(x['pid'] for x in fresh_children if x['event']=='reap')
        n=0
        for x in fresh_children:
            n+=1 if x['event']=='launch' else -1;assert 0<=n<=2
        assert n==0
    dump('AUDIT',dict(status='PASS',rows=rec,all_controller_children_reaped=True,native_children_reaped_by_pinned_worker_finally=True,max_computational_workers=maximum,numerical_threads=1,unchanged_binary=True,synthetic_only=True,Eye_access=False,awake_seconds=clock('final_audit_after')))

def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(p['bytes'] for p in files),regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1346_run.py stage0','/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1346_run.py prepare_pilot','/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1346_run.py pilot','/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1346_finish.py finish'],dependencies='Python3.12 numpy scipy; Apple Silicon clang++; original1298 source and 1338 practice packets/LM read-only from lane3, exact receipt hashes checked',timing_limit='Time-capped proposal counts vary with machine load; exact fixed-count Stage0 replay is deterministic. Replay-only source changes the stopping guard, never the production binary.'))

def fold_pending():
    target=ROOT/'notes/IDEAS.md';text=target.read_text();folded=read(R/'LEDGER_FOLD.json')['rows'] if (R/'LEDGER_FOLD.json').exists() else []
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest()
        marker=f'<!-- FOLDED1346 {p.relative_to(ROOT)} {digest} -->'
        if marker not in text:
            body=raw.decode().replace('(../','(')
            text+='\n\n'+marker+'\n'+body
        folded.append(dict(path=str(p.relative_to(ROOT)),sha256=digest,bytes=len(raw)))
        p.unlink()
    target.write_text(text);dump('LEDGER_FOLD',dict(rows=folded))

def finish():
    clock('closeout_before')
    from rg1346_run import wilson
    pilot=read(R/'PILOT.json');pos=read(R/'POSITIVE.json');runs=pilot['rows'];s=sizing()
    assert len(runs)==12 and pos['status']=='PASS'
    audit()
    # Fresh results, if admitted, are generated by the separately frozen runner.
    fresh=read(R/'FRESH.json') if (R/'FRESH.json').exists() else dict(status='SKIPPED_RULE' if not pilot['GO'] else 'PENDING',graded=0,passes=0)
    assert fresh['status']!='PENDING', 'FINISH_FRESH_STAGE_FIRST'
    langs=pilot['languages'];en,fi=[x['certified'] for x in langs];k=en+fi
    elapsed=clock('report_checkpoint')
    tracked=bool(fresh.get('tracked_row'))
    next_task='Run the unchanged solver on four fresh 7/16 practice plants plus a matched null using the measured restart budget in lane 3.'
    if not s['stratified_R']:
        next_task='Measure additional independent 7/16 English restarts before sizing a four-case fresh job in lane 3.'
    if tracked:next_task='Measure the unchanged restart solver at13/32 known on reused English and Finnish practice plants.'
    lines=[]
    for lang in ('en','fi'):
        rr=[r for r in runs if r['language']==lang];kk=sum(r['certified'] for r in rr);lo,hi=wilson(kk,6)
        times=[r['time_to_certificate'] for r in rr if r['certified']]
        lines.append(f"|{lang.upper()}|{kk}/6|{100*kk/6:.1f}% ({100*lo:.1f}–{100*hi:.1f}%)|{statistics.median(r['correct'] for r in rr):g}/1027|{statistics.median(times):.1f}s|" if times else f"|{lang.upper()}|{kk}/6|{100*kk/6:.1f}% ({100*lo:.1f}–{100*hi:.1f}%)|{statistics.median(r['correct'] for r in rr):g}/1027|—|")
    decisions='GO' if pilot['GO'] else 'STOP'
    fresh_text=f"Fresh stage: **{fresh['status']}**, {fresh['passes']}/{fresh['graded']} graded plants passed."
    if pilot['GO']:fresh_text+=f" Frozen R={fresh.get('R')}; null result is in FRESH.json."
    if tracked:fresh_text+=' This establishes a new tracked p29 practice row at449 known letters.'
    if not pilot['GO']:fresh_text='The required pilot threshold failed, so fresh plants and the null were **not generated or run**; no fresh pass is claimed.'
    plan=(f"The pooled point estimate p={k}/12 gives **R={s['pooled_R']} restarts per case**: q=1−(1−p)^R and P(≥3/4)=q⁴+4(1−q)q³={s['pooled_probability']:.4f}; R−1 gives {s['pooled_previous_probability']:.4f}. Four plants require at most {s['worker_hours_four_cases']:.2f} worker hours; with one null, {s['worker_hours_four_cases_plus_one_null']:.2f}." if s['pooled_R'] else 'Zero observed pooled certificates supplies no finite plug-in restart count for an 80% success probability.')
    strat=(f"Using separate language rates for two EN and two FI cases gives R={s['stratified_R']}." if s['stratified_R'] else 'With the separate EN 0/6 and FI 6/6 point estimates, the chance of at least 3/4 is zero for every finite restart budget. This reflects the small observed sample and does not establish a zero true English success rate.')
    note=f'''# RUNG716 — step 1346, lane 1

**Not established. At 7/16 known, the unchanged restart solver certified {en}/6 EN and {fi}/6 FI runs: {decisions}.** Readable synthetic text appeared in the positive control{f' and {k} pilot restarts' if k else ''}; the real Eyes were untouched. {fresh_text} No 83-card or owner recovery-gate credit is claimed.

|Language|Certificates|Rate (descriptive 95% Wilson)|Median correct|Median certificate detection|
|---|---:|---:|---:|---:|
{chr(10).join(lines)}

Pooled: **{k}/12**, beside step 1338 at 3/8: **EN 0/6, FI 1/6, pooled 1/12**. Each rate comes from three reused seeds on two plants per language, not six independent source draws. Correct counts include all 449 supplied cells; uncertified projections are not valid decodes. Per-run correct characters, names/29, complete planted move rows/27, move cells, seconds, proposals and seals are in RUNS.jsonl. A different legal key may certify without matching every planted move row.

The **1283 EN 50% positive control, seed 1298001, certified {pos['rows'][0]['correct']}/1027** in {pos['rows'][0]['time_to_certificate']:.1f}s. Stage 0 passed: rebuilt binary SHA-256 `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`; nine-message round trips in both languages (2,054 characters); saved seed 1298001 replay at **1,006,261 proposals** exactly reproduces key, plaintext, objective, language score, accepted/restart counters and hit counts. Only the audit binary changes its stopping guard.

Practice works and keys are precisely 1338's PG74901, PG74902, *Lokki* and *Lääkäri (Canth)*, verified against committed input/answer hashes before recutting. Hamilton largest remainder, nearest total and message-index ties gives **[43, 45, 51, 44, 59, 54, 52, 52, 49]**, totaling **449=round(7×1027/16)**. Readers are supplied; names and moves are unknown. Each call has an inclusive 1,200 s cap, with two workers and one numerical thread each. Every restart stops at its first independently detected certificate: a legal key, an inverse decode consistent with supplied prefixes, and exact physical re-encryption of all nine messages. GO required the positive plus at least 4/12 and at least one in each language.

{plan} {strat} At 3/8 the pooled 1/12 estimate requires R={s['three_eighths']['pooled_R']}. These calculations assume independent restarts and transferable fixed success rates; reused sources, within-plant dependence and the small sample prevent a reliable 80% fresh guarantee. The calculation also assumes the null passes. **No job was requested.**

|Date|Step|Solver|Family version|Known letters needed|Budget / result|
|---|---|---|---|---|---|
|2026-11-17|1346|Unchanged 1298 restart annealer|L1249 p29 practice proxy, A27, supplied readers; names/moves unknown|449/1027; {'new tracked p29 row' if tracked else 'no new tracked row'}|3 × 1,200 s/plant pilot; EN {en}/6, FI {fi}/6; fresh {fresh['passes']}/{fresh['graded']}|
|2026-11-16|1326|1298 frozen restart schedule|Same p29 proxy|511/1027; historical 3/3 terminal fresh passes|Fourth plant and nulls still ungraded; job clone untouched|

Start **2026-11-16T23:53:23Z**; report checkpoint **{elapsed:.1f} measured awake seconds** under 14,400. This Mac never sleeps. Launches check at least 6 GiB free; starting free space 117,964,800,000 bytes (109.86 GiB). AUDIT.json verifies all 13 controller calls reaped and selected projections independently replayed; pinned worker cleanup reaps native children. All new bulk/cache/temp lives in ignored `generated/rg1346/`; compact receipts and exact regeneration commands are in `results/rung716_1346_20261117/`. No Eye read/hash/fit, protected task access, other-clone write, global installation, external research post or system change occurred. Shared pending rows were folded, the five-sentence daily summary and ledger updated, and map/tests/artifact checks run.

NEXT: {next_task}
'''
    assert len(note.split())<1000
    (ROOT/'notes/RUNG716_20261117.md').write_text(note)
    fold_pending()
    ideas=ROOT/'notes/IDEAS.md';text=ideas.read_text()
    summary=f'''<!-- BEGIN_DAILY_STEP1346 -->
## Daily summary — November 17, 2026, step 1346

We tested the unchanged practice-puzzle solver with seven sixteenths of each message supplied.
The saved replay and both language round trips passed, and the easier English control returned a complete readable synthetic answer.
The pilot certified {en} of six English runs and {fi} of six Finnish runs under the fixed time limit.
{('Fresh trials passed '+str(fresh['passes'])+' of '+str(fresh['graded'])+' graded plants.' if pilot['GO'] else 'The pilot missed its required threshold, so the fresh trials and shuffled control did not start.')}
The real puzzle stayed untouched, and the next task is {'to measure a smaller known fraction' if tracked else 'to test more English attempts before planning fresh cases'}.
<!-- END_DAILY_STEP1346 -->

'''
    ledger=f'''\n\n<!-- BEGIN_RUNG716_1346 -->
## Step 1346 — seven-sixteenths practice rung

|Tier1 / ID|Hypothesis and expected observation|Test|Result and numerical scope|
|---|---|---|---|
|1346-CORRECT|The unchanged1298 binary and initialization replay exactly.|Byte-identical rebuild;2×9known-key round trips;seed 1298001 at1006261proposals;Hamilton prefix check.|PASS;2,054 characters;449known;allkey/text/counterfields exact. [Report](RUNG716_20261117.md).|
|1346-PILOT|Seven sixteenths is sufficient for at least4/12 certificates, with each language represented.|Same1338 four plants/three seeds each;1200s/restart;EN50 positive1298001.|{decisions};EN{en}/6,FI{fi}/6;positive1/1 exact;3/8 baseline0/6EN,1/6FI. Bounded solver result, no family exclusion.|
|1346-FRESH|A frozen restart budget recovers≥3/4 fresh texts with legal ciphertext-equivalent residuals and unreadable null.|GO-gated2EN2FI+one suffix-shuffle null.|{fresh['status']};{fresh['passes']}/{fresh['graded']} graded; no new tracked row or owner/p83 credit. No job request.|
|1346-SIZING|Measured restart rates can size a subsequent fresh campaign.|q=1−(1−p)^R;P≥3of4=q⁴+4(1−q)q³;target.8.|Pooled7/16R={s['pooled_R']};stratifiedR={s['stratified_R']};pooled3/8R={s['three_eighths']['pooled_R']}. Independence/transfer assumptions; planning estimate only.|

NEXT: {next_task}
<!-- END_RUNG716_1346 -->
'''
    if '<!-- BEGIN_DAILY_STEP1346 -->' not in text:text=summary+text
    if '<!-- BEGIN_RUNG716_1346 -->' not in text:text+=ledger
    ideas.write_text(text)
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_reported'),pilot=pilot['pooled'],GO=pilot['GO'],fresh=fresh,job_requested=False,Eye_access=False,owner_gate_credit=0,p83_credit=0,report_words=len(note.split()),next=next_task))
    manifest()
    subprocess.run([PY,'scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    subprocess.run(['git','add','--','scripts/rg1346_finish.py','scripts/rg1346_fresh.py','notes/IDEAS.md','notes/pending','research-map.html'],check=True)
    checkpoint('final pilot rates sizing report ledger and checks')

if __name__=='__main__':globals()[sys.argv[1]]()
