"""Independent physical replay and compact TCCHRON1307 closeout."""
from tx1307_run import *
import statistics

def physical(p,key,text):
    hits=0;total=0
    for b,row in enumerate(text):
        cards=dict(enumerate(key['q']))
        for t,x in enumerate(row):
            hits+=cards[p['readers'][x]]==p['ciphertext'][b][t];total+=1
            cards={r:cards[(key['T'][x][r]+1)%p['n']]for r in range(p['n'])}
    return hits,total

def replay():
    clock('replay_before');audit=[]
    for pp in read(R/'RESTORE.json')['pins']+read(R/'RESTORE.json')['public_bodies']:
        assert pin(ROOT/pp['path'])==pp
    for pp in read(R/'FREEZE.json')['sources']:assert pin(ROOT/pp['path'])==pp
    assert pin(G/'search.cpp')['sha256']==read(PR/'NATIVE_PATCH.json')['derived']['sha256']
    for r in map(json.loads,(R/'INPUTS.jsonl').read_text().splitlines()):
        if 'ties_sha256'in r:
            p=read(ROOT/r['input']['path']);assert pin(ROOT/r['input']['path'])==r['input']
            assert hashlib.sha256(json.dumps(p['ties'],separators=(',',':')).encode()).hexdigest()==r['ties_sha256']
    seals={}
    for sp in sorted(R.glob('SEAL_*.json')):
        for pp in read(sp)['outputs']:assert pin(ROOT/pp['path'])==pp;seals[Path(pp['path']).stem]=pp
    for tag,pp in sorted(seals.items()):
        p=read(G/'inputs'/(tag+'.json'));o=read(ROOT/pp['path']);w=read(G/'outputs'/(tag+'.warm.json'));sm=read(G/'outputs'/(tag+'.smoother.json'))
        for text in (o['plaintext'],w['plaintext'],sm['plaintext'],sm['last_plaintext']):assert violations(text,p['ties'])==0
        hits,total=physical(p,o['key'],o['plaintext']);cert=certificate(p,o['key'],o['plaintext'])
        assert cert==o['certificate'];assert (hits==total)==cert
        assert abs(lm_score(o['plaintext'],p['language'])-o['lm'])<1e-7
        audit.append(dict(tag=tag,physical_hits=hits,characters=total,certificate=cert,tie_violations=0))
    for logfile in ('CHILDREN','CONTROLLERS'):
        rr=[json.loads(x)for x in (R/(logfile+'.jsonl')).read_text().splitlines()]
        launch=sorted(r['pid']for r in rr if r['event']=='launch');reap=sorted(r['pid']for r in rr if r['event']=='reap')
        assert launch==reap and all(r['reaped']and r['returncode']==0 for r in rr if r['event']=='reap')
    dump('REPLAY',dict(status='PASS',rows=audit,physical_characters=sum(r['characters']for r in audit),zero_tie_violations=True,all_children_reaped=True,source_pins_unchanged=True))
    clock('replay_checkpoint');return audit

def fold_pending(text):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pp=pin(p);marker='<!-- FOLDED1307 '+pp['path']+' '+pp['sha256']+' -->';body=p.read_text()
        def fix(m):
            target=m[2]
            if not target.startswith('../'):return m[0]
            dest=(p.parent/target.split('#',1)[0]).resolve()
            if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists()or not dest.is_relative_to(ROOT):return m[0]
            return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if'#'in target else'')+m[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',fix,body)
        if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(pp);p.unlink()
    dump('LEDGER_FOLD',dict(rows=folded));return text

def aggregate(rows):
    keys=sorted({(r['language'],r['fraction'],r['arm'])for r in rows})
    return [dict(language=lang,fraction=frac,arm=arm,calls=len(rr),passes=sum(r['success']for r in rr),
        median_correct=statistics.median(r['correct']for r in rr),
        warm_correct=[r['warm_correct']for r in rr],median_warm=statistics.median(r['warm_correct']for r in rr),
        median_smoother=statistics.median(r['smoother_correct']for r in rr))
        for lang,frac,arm in keys for rr in [[r for r in rows if(r['language'],r['fraction'],r['arm'])==(lang,frac,arm)]]]

def finish():
    clock('closeout_before');audit=replay();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json')if(R/'STAGE1.json').exists()else None;s2=read(R/'STAGE2.json')if(R/'STAGE2.json').exists()else None
    rows=(s1['rows']if s1 else[])+(s2['rows']if s2 else[]);agg=aggregate(rows)
    lowest={arm:{lang:min(r['fraction']for r in rows if r['language']==lang and r['arm']==arm and r['success'])
        for lang in ('en','fi')if any(r['language']==lang and r['arm']==arm and r['success']for r in rows)}for arm in ('NONE','TRUE','SHUFFLED','DETECTED')}
    if s0['status']!='PASS':answer='The 900-second English 75% full-pipeline control failed; the prescribed stop rule prevents the pilot.'
    elif not any(s1['lift'].values()):answer='Ties do not replace known letters in this solver at25%, even when the warm start uses every copy class.'
    else:answer='The chronological tied warm start shows a development lift; the conditional controls below delimit it.'
    nxt='Build a chronological p29 warm start that keeps exact partial card names and legal moves open across copy classes, starting with Finnish25%.'
    if s0['status']!='PASS':nxt='Diagnose the English 75% chronological warm-start control before another lower-known-letter pilot.'
    if any(frac<=.1 for frac in lowest['DETECTED'].values()):nxt='Freeze and run the fresh p29 cohort at the lowest passing DETECTED rung, with sealed outputs and matched nulls.'
    def low(arm):return '; '.join(lang.upper()+': '+(str(int(lowest[arm][lang]*100))+'%'if lang in lowest[arm]else'none')for lang in ('en','fi'))
    display=agg or aggregate([s0['positive']])
    table='\n'.join('|'+r['language'].upper()+' '+str(int(r['fraction']*100))+'% '+r['arm']+'|'+str(r['passes'])+'/'+str(r['calls'])+'|'+f"{r['median_correct']:g}"+'|'+', '.join(map(str,r['warm_correct']))+'|'+f"{r['median_smoother']:g}"+'|'for r in display)
    verdict='; '.join(lang.upper()+': '+('LIFT'if v else'NO LIFT')for lang,v in s1['lift'].items())if s1 else'not run'
    structural='; '.join(lang.upper()+': '+('structural lift'if v else'no structural lift')for lang,v in (s2 or{}).get('structural',{}).items())
    if not structural:structural='not run: no qualifying pilot lift'if s1 and not any(s1['lift'].values())else'not run'
    later='No 10%/0%, DETECTED or null calls were authorized by the pilot result.'if s1 and not any(s1['lift'].values())else('Conditional stage: '+s2['status']+'.'if s2 else'No 25% pilot or lower calls: the required positive-control rule forbids them.')
    diagnostic=read(R/'GRADE_positive75.json')['rows'][0]if(R/'GRADE_positive75.json').exists()else None
    readable=sum(r['success']for r in rows)+int(s0['positive']['success'])
    diagnostic_readable=bool(diagnostic and diagnostic['success'])
    readable_statement=f'Readable synthetic practice text appeared in {readable} counted, certified call(s), including the required English 75% control.'if readable else'Readable synthetic practice text appeared only in the uncounted setup timing diagnostic.'if diagnostic_readable else'No readable practice text appeared.'
    note=f'''# TCCHRON — step1307, lane1

**{answer}** {readable_statement} Synthetic development data only; no Eye ciphertext read/hash/fit, new cohort, p83 frontier or owner-gate credit.

|Cell /arm|Passes /seeds|Median correct /1027|Warm correct by seed|Raw smoother median|
|---|---:|---:|---|---:|
{table}

Pass requires ≥1007/1027 plus independent exact all-nine re-encryption under a legal key satisfying supplied letters and arm ties. The same witness certifies every residual difference as ciphertext-equivalent. Counts include supplied letters; uncertified projections are not recovered passages. Warm counts measure the selected rounded key before annealing; raw smoother counts measure its tied projected text. Per-call names, certificates, true/selected LM and timings are in GRADE receipts.

**NONE versus TRUE:** {verdict}. **TRUE versus SHUFFLED:** {structural}. Lift means one more passing seed, or ≥150 characters in median accuracy. Lowest observed passes, excluding the separate75% control: NONE {low('NONE')}; TRUE {low('TRUE')}; SHUFFLED {low('SHUFFLED')}; DETECTED {low('DETECTED')}. {later}

The new warm proposal retains ≤60 seconds of inherited 1266 prefix initialization and then reads all 1,027 observations in body/time order within a 120-second total allowance. Every hidden decision belongs to one class; later members are forced. Previous-sweep emission and LM evidence supplies backward class information. A single shared pair of name/action tables serves all members. Both prefix and chronological candidates receive the unchanged exhaustive legal rounding; the unchanged 1301 objective selects the starting key. Soft intermediate paths remain heuristic projections, with no claim that every forced emission is physically possible. Every intermediate class text, selected warm text and annealer output has zero tie violations. The annealer source hash, scoring, move law, schedule, rounding and certifier remain pinned to 1301.

TRUE has 651 classes; frozen DETECTED has 697 (seed 13011218, six of 18 windows dropped), not validated blind 29-card detection. SHUFFLED keeps the exact size profile, opening tree and two excluded edit cells. It protects every entire TRUE class touching a supplied letter before permuting other positions, so supplied letters never propagate into shuffled members; the audit finds zero wrong propagated letters. All arm/rung tie hashes were recorded before graded calls; the two search seeds are 1307001/1307002.

Correctness checks: bitwise rebuilt English/Finnish LMs and original public-source pins; 1301's five-row table replayed from receipts without reruns; three known-key round trips, 3,081/3,081; whole-text full smoother check, 1,027/1,027; all four 0%-known arms execute. English 75% positive: {s0['positive']['correct']}/1027, {s0['positive']['names_correct']}/29 names, certificate={s0['positive']['certificate']}; true/selected LM {s0['positive']['true_LM']:.1f}/{s0['positive']['selected_LM']:.1f}. The first positive is an uncounted timing diagnostic: 1027/1027, certified, but its warm phase overshot 120s by 0.23s. A four-second reserve changed the nominal prefix/full split from60/60 to58/58 seconds, and the control was repeated before the pilot. This is not a seed replicate or a causal budget comparison. The sandbox denied an early stop of that owned child; it finished under its timer and was reaped. Independent final replay covers {sum(r['characters']for r in audit):,} emissions. Outputs were sealed before grading; separation is procedural, not OS isolation. Every native child was timed and reaped; at most two single-thread workers.

|Date|Step|Solver /version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1307|Chronological1266 warm start +1283/1301 annealer; narrow L1249, names unknown,p29; NONE/TRUE/DETECTED|NONE {low('NONE')}; TRUE {low('TRUE')}; DETECTED {low('DETECTED')};75% EN control separate|900s inclusive/call;0%1500s conditional;120s warm;2workers|

Start 2026-11-11T06:45:47Z; 12,600-second measured-awake cap, UTC checks/checkpoints per stage. Initial free disk 13.66 GiB; every child launch ≥6 GiB. Bulk/cache/temp: generated/tx1307; receipts: results/tcchron_1307_20261111. No installs, accounts, game, contacts/posts, other-lane reads/writes, other-process intervention or system/power changes. Historical sources/receipts and AGENTS preserved.

NEXT: {nxt}
'''
    (ROOT/'notes/TCCHRON_20261111.md').write_text(note)
    dump('SUMMARY',dict(answer=answer,rows=rows,aggregate=agg,lowest=lowest,NONE_TRUE=(s1 or{}).get('lift',{}),TRUE_SHUFFLED=(s2 or{}).get('structural',{}),readable_practice_calls=readable,diagnostic_readable=diagnostic_readable,diagnostic=diagnostic,positive=s0['positive'],owner_gate_credit=0,next=nxt))
    dump('STAGES',dict(stage0=s0['status'],stage1='COMPLETE'if s1 else'NOT_RUN_POSITIVE_CONTROL_RULE',stage2=s2['status']if s2 else'NOT_RUN_PREREQUISITE',blocker=None if s1 else'Task Stage0 explicitly says failure: stop and report. Required English75% pipeline does not pass.',fresh_cohort='FORBIDDEN_THIS_STEP',eyes='SYNTHETIC_ONLY'))
    ledger=ROOT/'notes/IDEAS.md';text=fold_pending(ledger.read_text());already1301='<!-- BEGIN_TCTIES1301 -->'in text;assert already1301,'Restore1301ledger from compact report before closeout'
    summary=f'''<!-- BEGIN_DAILY_STEP1307 -->
## Daily summary — November 11, 2026, step1307

We changed the practice-puzzle warm start so repeated passages share one letter choice from the beginning of the search.
The rebuilt program passed three complete-key checks and recovered {s0['positive']['correct']} of 1,027 letters in the English control with three quarters supplied.
{('At a quarter supplied, '+('; '.join(r['language'].upper()+' '+r['arm']+' recovered a median '+f"{r['median_correct']:g}"for r in agg if r['fraction']==.25))+'.')if s1 else'The control stop rule prevented the harder pilot.'}
The real puzzle was never read or fitted, and the development result gives no permission to attempt it.
{('The next task is to diagnose why the time-bounded warm start loses the required control before trying the harder cases.'if s0['status']!='PASS'else'The next task is to keep exact card-name and move possibilities open while repeated passages share their letter choices.')}
<!-- END_DAILY_STEP1307 -->

'''
    block=f'''\n\n<!-- BEGIN_TCCHRON1307 -->
### TCCHRON — step1307

|Tier|Hypothesis|Expected observation /test|Result /scope|
|---|---|---|---|
|1|Chronological copy-class smoothing substitutes for supplied letters on the29-card practice puzzle.|FI25% and EN25%, NONE/TRUE, two seeds each,900s; structural control SHUFFLED only after lift; ≥1007/1027 plus exact all-nine certificate.|{'NOTHING'if s1 and not any(s1['lift'].values())else'UNCLEAR'}: {answer} {verdict}. [Report](TCCHRON_20261111.md).|
|1|The smoother respects all ties and clean shuffled controls avoid wrong-letter propagation.|3 known keys/3081 characters, whole text1027,0%-known arms, English75%positive; hash every tie set before grading.|Exact checks PASS; full pipeline {s0['status']}: zero tie violations; positive {s0['positive']['correct']}/1027, certificate={s0['positive']['certificate']}; zero wrong SHUFFLED propagated letters. No Eye fit or owner-gate credit.|

Numerical line: {'; '.join(r['language'].upper()+' '+str(int(r['fraction']*100))+'% '+r['arm']+' '+str(r['passes'])+'/'+str(r['calls'])+' passes, median '+f"{r['median_correct']:g}"+'/1027, warm '+str(r['warm_correct'])for r in display)}. The uncounted setup timing diagnostic recovered 1027/1027 but exceeded its warm allowance by0.23s.

|Date|Step|Solver /version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1307|Chronological1266 +1283/1301; narrow L1249, names unknown,p29; NONE/TRUE/DETECTED|NONE {low('NONE')}; TRUE {low('TRUE')}; DETECTED {low('DETECTED')}|900s/call;0%1500s conditional;120s warm;2workers|

NEXT: {nxt}
<!-- END_TCCHRON1307 -->
'''
    assert '<!-- BEGIN_TCCHRON1307 -->'not in text;ledger.write_text(summary+text+block)
    mp=ROOT/'data/research-map.json';data=read(mp);reconciled=[]
    for node in data['nodes']:
        if node['id']in ('deck-shuffles','tc-k0-unpowered-1234'):
            assert any(e['path']=='notes/TCTIES_20261111.md'for e in node['evidence'])
            node['evidence'].append(dict(label='TCCHRON1307 chronological tied warm-start controls',path='notes/TCCHRON_20261111.md'))
            numbers='; '.join(r['language'].upper()+' '+r['arm']+' median '+f"{r['median_correct']:g}"+'/1027, passes '+str(r['passes'])+'/'+str(r['calls'])for r in agg if r['fraction']==.25)
            if not numbers:numbers='English75% final control '+str(s0['positive']['correct'])+'/1027, certificate='+str(s0['positive']['certificate'])+';25%pilot forbidden by the control rule'
            node['observed']+=' Step1307 p29/names-unknown chronological whole-class warm start: '+verdict+'. '+numbers+'. No Eye fit or owner-gate credit.'
            node['limits']+=' Step1307 uses reused1283 development plants, two seeds per arm and supplied651-class S3 geometry; the tied soft initializer remains a projected heuristic. No full-size or family-exclusion claim.';node['next']=nxt;reconciled.append(node['id'])
    write(mp,data);dump('LEDGER_RECONCILIATION',dict(step1301='Already present in IDEAS and both existing map nodes; verified and preserved without duplicates.',step1307='Added rows and evidence to existing nodes.',map_nodes=reconciled))
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(p['bytes']for p in files),regeneration='/Users/vycdev/eyeloop/venv/bin/python -B scripts/tx1307_run.py setup; positive; if STAGE0 PASS,pilot; if lifted,scripts/tx1307_ladder.py. Use a new authorized clock and owned paths for reruns. Restore original1283 public source bulk first. No timed output is regenerated from answers.',dependencies='Python3.12,numpy,scipy,clang++; one thread per worker; no installations',timing='Source,LM,plants,ties reproduce exactly; timed heuristic paths may differ.'))
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_checkpoint'),free_bytes=shutil.disk_usage(ROOT).free,note_words=len(note.split()),all_children_reaped=True,next=nxt))
    print(json.dumps(read(R/'SUMMARY.json')),flush=True)
if __name__=='__main__':finish()
