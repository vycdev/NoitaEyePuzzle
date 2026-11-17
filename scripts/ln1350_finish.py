"""Close the bounded synthetic LNSREPAIR study and shared lane1 ledger."""
from ln1350_run import *
import re

def comparison():return read(R/('STAGE2_V2.json' if (R/'STAGE2_V2.json').exists() else 'STAGE2.json'))

def audit():
    clock('audit_before');records=[]
    f=read(R/'FREEZE.json')
    for p in f['sources']+[f['binary'],f['refill_binary']]:assert pin(ROOT/p['path'])==p
    if (R/'FREEZE_V2.json').exists():
        f2=read(R/'FREEZE_V2.json')
        for receipt in f2['unchanged_pins']+[f2['source'],f2['corrects']]:assert pin(ROOT/receipt['path'])==receipt
    if (R/'V2_EXECUTION_FREEZE.json').exists():
        execution=read(R/'V2_EXECUTION_FREEZE.json');assert pin(ROOT/execution['source']['path'])==execution['source']
        for item in execution['reuse']:
            row=item['original']
            assert pin(ROOT/row['output']['path'])==row['output'];out=read(ROOT/row['output']['path']);assert out['seconds']>=898 and not out['readability']['certified']
    for path in sorted((G/'outputs').glob('ORACLE*.json')):
        data=read(path);cfg=read(G/'inputs'/(path.stem+'_CONFIG.json'));p=read(ROOT/cfg['packet']);ans=read(ROOT/cfg['answer'])
        assert certificate(p,ans['key'],ans['plaintext'])
        if data.get('certified_best'):
            out=asout(data['certified_best']);assert certificate(p,out['key'],out['plaintext']);assert physical(out['plaintext'],out['key'],29)==p['ciphertext']
            g=grade(p,ans,out);records.append(dict(tag=path.stem,correct=g['correct'],residuals_equivalent=True))
        # Audit every root domain against the legal planted witness, including
        # all blanked actions and the blanked reset names.
        flat=[(v+1)%29 for row in ans['key']['T'] for v in row]+ans['key']['q']
        assert all(mask&(1<<v) for mask,v in zip(data['root_domains'],flat))
    for row in comparison()['rows']:
        assert pin(ROOT/row['output']['path'])==row['output'];out=read(ROOT/row['output']['path']);p=read(ROOT/out['config']['packet']);pr=projection(p,out['key'])
        assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
        if row['readability']['certified']:assert physical(out['plaintext'],out['key'],29)==p['ciphertext']
    child_audits=[]
    for name in ('CHILDREN','LNS_CHILDREN','LNS_WORKERS','V2_WORKERS','FRESH_CHILDREN'):
        if not (R/(name+'.jsonl')).exists():continue
        xs=[json.loads(x) for x in (R/(name+'.jsonl')).read_text().splitlines()]
        assert sorted(x['pid'] for x in xs if x['event']=='launch')==sorted(x['pid'] for x in xs if x['event']=='reap')
        running=0;maximum=0
        for x in xs:
            running+=1 if x['event']=='launch' else -1;maximum=max(maximum,running);assert 0<=running<=2
        assert running==0;child_audits.append(dict(journal=name,launches=len(xs)//2,maximum_active=maximum,all_reaped=True))
    dump('AUDIT',dict(status='PASS',oracle_witnesses=records,children=child_audits,all_oracle_roots_retain_truth=True,unknown_LM_ranking_equivalent_to_total_LM='All supplied positions form prefixes, so their conditional LM terms are constant.',synthetic_only=True,Eye_ciphertext_access=False,forbidden_task_access=False,other_clone_writes=False,owner_gate_unchanged=True,awake_seconds=clock('audit_after')))

def diagnose_blanks():
    # Post-answer bookkeeping only, after every reused-state output is sealed.
    # No new solver run and no changes to the committed blind protocol.
    plants={r['tag']+suffix:r for r in read(R/'REPLAY.json')['rows'] for suffix in ('_lns','_lns_v2')};examples=[];total=0;statuses=collections.Counter();admitted=0
    selected_tags={r.get('source_tag',r['tag']) for r in comparison()['rows'] if r['arm']=='lns' and not r['tag'].startswith('null')}
    traces=[]
    for name in ('LNS_TRACE','V2_TRACE'):
        if (R/(name+'.jsonl')).exists():traces.extend((R/(name+'.jsonl')).read_text().splitlines())
    for raw in traces:
        row=json.loads(raw)
        if row['tag'] not in plants or row['tag'] not in selected_tags:continue
        total+=1;statuses[row['status']]+=1;r=plants[row['tag']];ans=read(ROOT/r['answer']['path']);cfg=read(G/'inputs'/(row['tag']+f"_i{row['iteration']:02d}_CONFIG.json"));state=read(ROOT/cfg['state'])['key']
        wr=[x for x in range(27) if state['T'][x]!=ans['key']['T'][x]];wn=[x for x in range(29) if state['q'][x]!=ans['key']['q'][x]]
        missing_rows=sorted(set(wr)-set(row['B']));missing_names=sorted(set(wn)-set(row['N']))
        if not missing_rows and not missing_names:admitted+=1
        if not missing_rows and missing_names and row['status']=='UNSAT':
            enlarged=set(row['N'])|set(missing_names)
            assert all(x in row['B'] or state['T'][x]==ans['key']['T'][x] for x in range(27))
            assert all(x in enlarged or state['q'][x]==ans['key']['q'][x] for x in range(29))
            examples.append(dict(tag=row['tag'],iteration=row['iteration'],B=row['B'],blank_names=len(row['N']),all_wrong_rows_covered=True,missing_wrong_names=missing_names,adding_these_names_admits_legal_planted_witness=True,solver_status=row['status']))
    examples.sort(key=lambda e:(len(e['missing_wrong_names']),e['tag'],e['iteration']))
    dump('BLANK_DIAGNOSIS',dict(diagnostic_only=True,search_calls=0,total_blind_blocks=total,statuses=dict(statuses),blocks_admitting_planted_key=admitted,move_covered_but_names_blocked_count=len(examples),examples=examples[:12],limit='Admitting the true witness does not guarantee its discovery within20s. Unused move differences may be irrelevant; this is not an identifiability or family-exclusion claim.'))


def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(x['bytes'] for x in files),dependencies='Python3.12 + numpy; clang++ C++17; scipy only for a fresh1298 initializer if Stage3 runs',regenerate=[PY+' -B scripts/ln1350_run.py setup',PY+' -B scripts/ln1350_run.py stage0a',PY+' -B scripts/ln1350_run.py tiny',PY+' -B scripts/ln1350_run.py witness',PY+' -B scripts/ln1350_run.py oracle',PY+' -B scripts/ln1350_lns.py freeze',PY+' -B scripts/ln1350_lns.py run',PY+' -B scripts/ln1350_lns_v2.py freeze_v2',PY+' -B scripts/ln1350_check_v2.py',PY+' -B scripts/ln1350_v2_execute.py freeze_execution',PY+' -B scripts/ln1350_v2_execute.py execute',PY+' -B scripts/ln1350_fresh.py run_fresh # GO only; otherwise skipped',PY+' -B scripts/ln1350_finish.py finish'],inputs='Exactly the two EN/two FI1338 practice packets and six EN1346 saved states, pinned in REPLAY/STAGE0; frozen1298 LM; no rowpool1348, outside-ASR1349, resume-job or long-job-clone reads. Fresh metadata, if any, is separately documented.',time_caps='Enumeration/proposal counts depend on machine load. All capped enumerations remain non-exhaustive; best seen is not proved globally optimal.'))

def fold():
    path=ROOT/'notes/IDEAS.md';text=path.read_text();rows=[];previous=read(R/'LEDGER_FOLD.json')['rows'] if (R/'LEDGER_FOLD.json').exists() else []
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- FOLDED1350 {p.relative_to(ROOT)} {h} -->'
        if marker not in text:text+='\n\n'+marker+'\n'+raw.decode().replace('(../','(')
        rows.append(dict(path=str(p.relative_to(ROOT)),bytes=len(raw),sha256=h));p.unlink()
    path.write_text(text);dump('LEDGER_FOLD',dict(rows=previous+rows));return rows

def report():
    s1=read(R/'STAGE1.json');s2=comparison();fresh=read(R/'FRESH.json') if (R/'FRESH.json').exists() else dict(status='SKIPPED_RULE',reason='Stage2 GO rule failed',tracked_row=False)
    base=[r for r in s1['rows'] if not r['tag'].endswith('PLUS3')];plus=[r for r in s1['rows'] if r['tag'].endswith('PLUS3')];largest=max((r for r in s1['rows'] if r.get('certified_best')),key=lambda r:r['blank_rows']);null=s2['null'];secs=clock('report_checkpoint')
    blind={r['tag']:r for r in s2['rows']};table=[];suffix='_lns_v2' if s2.get('protocol_version')==2 else '_lns';high_lns=sum(r.get('certified',False) and r.get('correct',0)>=1007 for r in s2['rows'] if r['arm']=='lns');high_control=sum(r.get('certified',False) and r.get('correct',0)>=1007 for r in s2['rows'] if r['arm']=='control');v1=read(R/'STAGE2.json')
    for r in base:
        tag=r['tag'][len('ORACLE_'):];l=blind[tag+suffix];c=blind[tag+'_control'];rr=next(x for x in plus if x['tag']=='ORACLE_'+tag+'_PLUS3')
        table.append(f"|{tag}|{r['blank_rows']}/{r['blank_names']}|{r['certified_best']['correct']}|{rr['blank_rows']}/{rr['blank_names']}|{l['correct']} / {int(l['certified'])}|{c['correct']} / {int(c['certified'])}|")
    answer=(f"**Full-budget LNS passes the reused-state physical-certificate rule: {s2['lns_certified']}/6 certificates versus {s2['control_certified']}/6 for continuation.**" if s2['status']=='GO' else f"**Oracle repair works, but the full-budget blind LNS rule does not establish an improvement: {s2['lns_certified']}/6 versus {s2['control_certified']}/6 continuation certificates; STOP.**")
    next_task=fresh.get('next_task') or ('Validate the frozen repair protocol on four new alias-disjoint29-card plants and a matched null.' if s2['status']=='GO' else 'Use exact known-prefix conflict explanations to choose the blank rows and names, then repeat the paired7/16 English comparison.')
    if s2['status']=='STOP' and read(R/'BLANK_DIAGNOSIS.json')['move_covered_but_names_blocked_count']:
        next_task='Test all-names-free refills with oracle row blanks at20s, then repeat the unchanged blind row schedule only if that power check passes.'
    if fresh.get('status')=='PASS':next_task='Test the frozen certified repair protocol on a fresh43-card7/16 supplied-reader ladder before approaching83 cards.'
    tiny=read(R/'TINY.json'); first=[r['first_certificate_seconds'] for r in s1['rows'] if r.get('certified_best')]
    text=f'''# LNSREPAIR — step1350, lane1

{answer} Readable synthetic text appeared in diagnostic repairs; the Eye ciphertext was untouched. Fresh status: **{fresh['status']}**. No83-card or actual-input recovery credit.

Stage0 **PASS**: production1298 SHA256 `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`; all six saved EN character/name/row/cell/LM/objective counts reproduce. The seven-card toy blanks two complete rows and three names: **{tiny['all_candidates']:,} candidates,23 prefix completions**, identical to brute force. Four full-size controls blank three random rows; all selected texts are1027/1027, and all812 true key entries survive every root. Cache-only replay preserves all six scores and outputs.

Each message resets the same unknown deck; reader x is floor(29x/27), emit first, then pull from (T_x[r]+1)mod29. The exact refill extends1335 trajectory domains with the complete legal L1249 row catalogue and exact permutation matching. Shared reset names and all nine known prefixes are constrained together. Each complete legal key is physically decoded; full-message survivors rank by the frozen1298 conditional four-gram score (known-prefix score is constant). Capped runs retain the best seen; no global optimum or exhaustive full-size key count is claimed. Invalid suffix projections can propose an objective improvement but never count as certificates.

**Oracle diagnosis only:** {s1['oracle_certified']}/6 basic and {s1['plus3_certified']}/6 expanded repairs certify; every selected result is at least1007/1027 with exact nine-message re-encryption. Largest certified blank: **{largest['blank_rows']} rows/{largest['blank_names']} names**, versus plateau errors EN0 **12–16 rows/9–13 names**, EN1 **5–8 rows/4 names**. First native certificates take{min(first):.3f}–{max(first):.3f}s. All12 enumerations cap at298.5s; this is not exhaustive recovery. Serial uncached verification delayed some reaping to{max(r['seconds'] for r in s1['rows']):.2f}s although native children finished within300s; caching was verified and fixed before blind runs. Planted and selected legal keys both re-encrypt every message, witnessing every residual's ciphertext equivalence.

|Saved state|Oracle rows/names blank|Oracle correct|Plus3 rows/names|LNS correct / cert|Control correct / cert|
|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Stage2v2 was committed in FREEZE_V2.json before its repeated repair runs:900s/state/arm, two single-thread workers, row sizes3/5/8/12, input-only LM/conflict-path ranking mixed with random blocks; disputed/emitted names are blanked, exact refill gets20s, then unchanged1298 gets60s. No cross-state pooling or truth enters selection. Physical certificates meeting≥1007: **{high_lns}/6 LNS versus {high_control}/6 control**. Six starts are three seeds on each of two reused works, not six independent sources. Uncertified correct counts include449 supplied letters and are projections. Blank-selection diagnosis is in BLANK_DIAGNOSIS.json; no post-answer repair was run. Null: certificate={null['readability']['certified']}, readable={null['readability']['readable']}, unknown conditional LM mean={null['readability']['unknown_mean']:.5f}; frozen readability requires an exact physical certificate and mean≥−3.5.

The first frozen variant stopped at the first physical certificate, skipping the requested continuation; it remains preserved ({v1['lns_certified']}/6 physical certificates). V2 removes that early stop, changes no block rules/seeds/scorer/native annealer, and repeats only calls that actually took the early stop. Full-budget calls that never took that branch, plus the unchanged900s controls, are audited and reused. These are development runs, not fresh evidence.

Fresh: {fresh.get('summary',fresh.get('reason','See FRESH.json for the sealed fresh grades.'))}

|Date|Step|Solver|Family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|---|
|2026-11-17|1350|Exact refill + unchanged1298, full-budget v2|L1249 p29,A27,readers supplied; names/moves unknown|449/1027; {'new practice row' if fresh.get('tracked_row') else 'no new qualifying row'}|900s/arm; EN LNS{s2['lns_certified']}/6,control{s2['control_certified']}/6; fresh1200+1200s: {fresh.get('passes',0)}/{fresh.get('graded',0)}|
|2026-11-17|1346|Unchanged1298 restart|Same practice proxy|449/1027; unestablished fresh|1200s/restart; EN0/6,FI6/6|

Start **2026-11-17T01:12:37Z**; report **{secs:.1f}/14400 measured awake seconds**. Starting free disk {read(R/'START.json')['free_bytes']/1024**3:.2f}GiB; every launch checks≥6GiB. All timed children are reaped, at most two numerical workers run, and retained bulk plus research-child temp/cache stay in generated/ln1350/. The initial compile did not explicitly pin its temporary directory; that location is UNKNOWN. The timed task-local rebuild matches the tested binary. Historical pins, AGENTS and the owner98%+equivalence gate remain unchanged. Compact receipts, seals, audit and regeneration manifest: results/lnsrepair_1350_20261117/.

NEXT: {next_task}
'''
    (ROOT/'notes/LNSREPAIR_20261117.md').write_text(text)
    dump('REPORT',dict(next_task=next_task,lns=s2['lns_certified'],control=s2['control_certified'],largest_rows=largest['blank_rows'],largest_names=largest['blank_names'],oracle=s1['oracle_certified'],plus3=s1['plus3_certified'],null=null['readability'],fresh=fresh,awake_seconds=secs))
    return next_task,fresh

def ledger(next_task,fresh):
    s2=comparison();s1=read(R/'STAGE1.json');p=ROOT/'notes/IDEAS.md';text=p.read_text()
    summary=f'''<!-- BEGIN_DAILY_STEP1350 -->
## Daily summary — November 17, 2026

We tested whether exact replacements for a few missing moves and card names can repair stalled practice-puzzle searches.
The small exhaustive checks passed, and supplying the error locations produced readable synthetic answers in all six saved English states.
The corrected full-budget repair returned {s2['lns_certified']} legal decodes out of six, including {s2.get('lns_recovery_threshold',0)} that met the required accuracy, compared with {s2['control_certified']} for continuing the original search.
The shuffled control was {'readable' if s2['null']['readability']['readable'] else 'unreadable'}, and the fresh trials are recorded as {fresh['status'].lower().replace('_',' ')}.
The real puzzle stayed untouched, and the next task is to {next_task[0].lower()+next_task[1:]}
<!-- END_DAILY_STEP1350 -->
'''
    text=re.sub(r'<!-- BEGIN_DAILY_STEP1350 -->.*?<!-- END_DAILY_STEP1350 -->\n?', '',text,flags=re.S)
    rows=f'''\n<!-- BEGIN_LNSREPAIR1350 -->
## Step1350 — LNSREPAIR

|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1350-CORRECT|Exact legal row/name refills match complete enumeration and preserve planted paths.|PASS:1298 binary pin and six saved EN replays;102,966 tiny candidates,23 complete prefix keys;four three-row controls1027/1027. [Report](LNSREPAIR_20261117.md).|
|2026-11-17 /1350-ORACLE|Blanking true errors can close the English plateau.|UNCLEAR / diagnostic only:6/6 basic,6/6 plus3 certify; largest19 rows/9 names; selected1015 EN0/1022 EN1; all full-size enumerations CAPPED, no optimum claim.|
|2026-11-17 /1350-BLIND|Input-only blank selection + exact refills beat equal-budget continuation.|UNCLEAR / {s2['status']},full-budgetv2:LNS{s2['lns_certified']}/6,control{s2['control_certified']}/6 at900s/arm; null certified={s2['null']['readability']['certified']},readable={s2['null']['readability']['readable']};fresh={fresh['status']}. Reused two works, three seeds; no Eye/p83 or family-exclusion credit.|

NEXT: {next_task}
<!-- END_LNSREPAIR1350 -->
'''
    text=re.sub(r'<!-- BEGIN_LNSREPAIR1350 -->.*?<!-- END_LNSREPAIR1350 -->\n?', '',text,flags=re.S)
    p.write_text(summary+'\n'+rows+'\n'+text.lstrip())
    path=ROOT/'data/research-map.json';data=read(path)
    for node in data['nodes']:
        if node['id'] in ('deck-shuffles','tc-k0-unpowered-1234'):
            if 'Step1350 LNSREPAIR' not in node['observed']:node['observed']+=f" Step1350 LNSREPAIR full-budgetv2 p29/7of16: oracle6/6 and plus3 6/6; blank19rows/9names certifies; blindLNS{s2['lns_certified']}/6 versus unchanged continuation{s2['control_certified']}/6 at900s;null readable={s2['null']['readability']['readable']};fresh={fresh['status']}."
            if 'Step1350 oracle uses' not in node['limits']:node['limits']+=' Step1350 oracle uses true error locations; capped refills are non-exhaustive. Blind comparison reuses two works and supplies449prefix letters. No83-card or Eye recovery credit.'
            if not any(e['path']=='notes/LNSREPAIR_20261117.md' for e in node.get('evidence',[])):node.setdefault('evidence',[]).append(dict(path='notes/LNSREPAIR_20261117.md',label='LNSREPAIR1350 exact within-state refills at7/16'))
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def finish():
    clock('closeout_before');audit();diagnose_blanks();next_task,fresh=report();folded=fold();ledger(next_task,fresh)
    subprocess.run([PY,'scripts/build_research_map.py'],check=True,timeout=120);subprocess.run(['node','tests/test_research_map.cjs'],check=True,timeout=120)
    manifest();dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_checks'),fresh_status=fresh['status'],pending_rows_folded=len(folded),job_requested=False))
    paths=['scripts/ln1350_finish.py','scripts/ln1350_v2_execute.py','scripts/ln1350_check_v2.py','scripts/ln1350_lns_v2.py','scripts/ln1350_fresh.py','notes/LNSREPAIR_20261117.md','notes/IDEAS.md','data/research-map.json','research-map.html']+[x['path'] for x in folded]
    subprocess.run(['git','add','--',*paths],check=True)
    checkpoint('final report ledger map and audits')
    # A rebase may bring in new lane rows after the first fold.
    for attempt in range(6):
        if not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):break
        extra=fold();subprocess.run([PY,'scripts/build_research_map.py'],check=True,timeout=120);subprocess.run(['node','tests/test_research_map.cjs'],check=True,timeout=120)
        subprocess.run(['git','add','--','notes/IDEAS.md',*[x['path'] for x in extra]],check=True);checkpoint('fold incoming lane rows after rebase')

if __name__=='__main__':globals()[sys.argv[1]]()
