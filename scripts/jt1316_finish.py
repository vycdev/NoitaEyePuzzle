"""Compact JOINTROUND receipts and lane-one ledger upkeep."""
from jt1316_run import *
import statistics

def physical(p,key,text):
    hits=0;total=0
    for b,row in enumerate(text):
        cards=dict(enumerate(key['q']))
        for t,x in enumerate(row):
            hits+=cards[p['readers'][x]]==p['ciphertext'][b][t];total+=1
            cards={r:cards[(key['T'][x][r]+1)%p['n']] for r in range(p['n'])}
    return hits,total

def replay():
    clock('replay_before');rows=[]
    for pp in read(R/'RESTORE.json')['pins']:assert pin(ROOT/pp['path'])==pp
    frozen=read(R/'STAGE2_INPUTS.json')
    for pp in frozen['pins']:assert pin(ROOT/pp['path'])==pp
    assert pin(R/'JOINT_FREEZE.json')==frozen['freeze']
    for sp in list(R.glob('SEAL_*.json'))+[R/'STAGE2_SEAL.json']:
        for pp in read(sp)['outputs']:assert pin(ROOT/pp['path'])==pp
    assert pin(G/'search')['sha256']==pin(OLDG/'search')['sha256']
    tags=[r['tag'] for r in read(R/'BASIN_STARTS.json')['rows']]
    for tag in tags:
        lang=tag.split('_')[1];p=read(G/f'inputs/basin_{lang}.json');a=read(G/f'answers/p29_{lang}.json')
        for suffix in ('.initial','.native'):
            out=parse(G/'outputs'/(tag+suffix));hits,total=physical(p,out['key'],out['plaintext'])
            assert hits==out['reader_hits']
            cert=certificate(p,out['key'],out['plaintext'])
            assert cert==(hits==total)
            assert legal(out['key'],29) and violations(out['plaintext'],p['ties'])==0
            rows.append(dict(tag=tag+suffix,physical_hits=hits,characters=total,**metrics(p,out,a)))
    for tag in oldtags(('NONE','TRUE','SHUFFLED')):
        p=read(OLDG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');out=read(G/'outputs'/(tag+'.joint.json'))
        hits,total=physical(p,out['key'],out['plaintext']);assert hits==out['reader_hits']
        assert certificate(p,out['key'],out['plaintext'])==(hits==total)
        assert legal(out['key'],29) and violations(out['plaintext'],p['ties'])==0
        rows.append(dict(tag=tag+'.joint',physical_hits=hits,characters=total,**metrics(p,out,a)))
    for r in read(R/'STAGE3.json').get('rows',[]):
        tag=r['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');out=parse(G/'outputs'/(tag+'.native'))
        hits,total=physical(p,out['key'],out['plaintext']);assert hits==out['reader_hits'] and out['proposals']==8392960
        assert certificate(p,out['key'],out['plaintext'])==(hits==total)
        assert legal(out['key'],29) and violations(out['plaintext'],p['ties'])==0
        rows.append(dict(tag=tag+'.native',physical_hits=hits,characters=total,**metrics(p,out,a)))
    events=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert collections.Counter(e['pid'] for e in events if e['event']=='launch')==collections.Counter(e['pid'] for e in events if e['event']=='reap')
    assert all(e['reaped'] and e['returncode']==0 for e in events if e['event']=='reap')
    dump('REPLAY',dict(status='PASS',rows=rows,physical_characters=sum(r['characters'] for r in rows),all_children_reaped=True,unchanged_1309_pins=True,zero_tie_violations=True,worker_deviation=read(R/'WORKER_DEVIATION.json')))
    clock('replay_checkpoint')

def fold_pending(text):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pp=pin(p);body=p.read_text();marker='<!-- FOLDED1316 '+pp['path']+' '+pp['sha256']+' -->'
        def rebase(m):
            target=m[2]
            if not target.startswith('../'):return m[0]
            dest=(p.parent/target.split('#',1)[0]).resolve()
            if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists() or not dest.is_relative_to(ROOT):return m[0]
            return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1] if '#' in target else '')+m[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(pp['path'])+' '+pp['sha256']+r' -->',text))
        if not already:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        pp['already_folded']=already;folded.append(pp);p.unlink()
    event('LEDGER_FOLD',dict(rows=folded));return text

def update_map():
    s=read(R/'SUMMARY.json');s2=read(R/'STAGE2.json');bas=read(R/'STAGE1_BASIN.json')
    p=ROOT/'data/research-map.json';data=read(p);ids={'deck-shuffles','tc-k0-unpowered-1234'}
    for node in data['nodes']:
        if node['id'] not in ids:continue
        if 'Step1316 JOINTROUND:' not in node['observed']:
            node['observed']+=' Step1316 JOINTROUND: exact1309 replay PASS; lowest oracle basin start450/1027 in both languages, '+str(sum(r['pass_rule'] for r in bas['rows']))+'/8 certified. Same-additive-objective joint legal gap0. Joint25% pooled median '+str(s2['pooled']['main']['existing'])+'→'+str(s2['pooled']['main']['joint'])+'; '+s2['status']+'; pilot'+str(s['pilot'].get('passes',0))+'/'+str(s['pilot'].get('calls',0))+'.'
            node['limits']+=' Step1316 uses reused synthetic plants and oracle corruption directions, not a general character-accuracy basin or owner-gate test. FI high start is809, not requested900. Joint beam and relaxed assignment bounds do not exclude stronger rounding or the puzzle family; no Eye fit or p83 credit.'
        node['next']=s['next']
        if not any(e['path']=='notes/JOINTROUND_20261111.md' for e in node['evidence']):
            node['evidence'].append(dict(label='JOINTROUND1316 basin, additive loss split and coupled legal beam',path='notes/JOINTROUND_20261111.md'))
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def finish():
    clock('closeout_before');replay()
    b=read(R/'STAGE1_BASIN.json');starts={r['tag']:r for r in read(R/'BASIN_STARTS.json')['rows']}
    s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');loss=read(R/'STAGE1_LOSS.json');controls=read(R/'STAGE2_CONTROLS.json')
    baspasses=sum(r['pass_rule'] for r in b['rows']);pilotpasses=s3.get('passes',0);pilotcalls=s3.get('calls',0)
    jointpasses=sum(r['pass_rule'] for r in s2['rows'])
    if s2['status']!='PASS':headline='The tested joint beam does not repair the 25% failure.'
    elif s3['status']=='TIME_LIMIT':headline='Joint rounding meets the warm rule, but the fixed-work pilot is incomplete within the original time cap.'
    elif pilotpasses>=2:headline=f'Joint rounding meets the warm rule and the pilot recovers{pilotpasses}/{pilotcalls} complete practice texts.'
    elif pilotcalls:headline=f'Joint rounding improves warm keys, but the pilot recovers only{pilotpasses}/{pilotcalls} texts and misses its2/4 rule.'
    else:headline='Joint rounding meets the warm rule, but the basin gate does not admit a full pilot.'
    answer=headline+' Existing independent rounding already attains the maximum additive soft-table score; its same-objective joint gap is zero.'
    nxt=('Replace the unconstrained soft move matrices with mixtures over exact L1249 legal moves, then replay the same 25% synthetic plants.' if s2['status']!='PASS' else 'Test the lowest successful joint-warm rung on a newly frozen balanced synthetic cohort with matched nulls.')
    if s2['status']=='PASS' and pilotpasses<2:nxt='Measure move and name errors in the sealed joint warm keys before another25% synthetic pilot.'
    if s3['status']=='TIME_LIMIT':nxt='Complete the remaining frozen joint-warm pilot calls before testing a new cohort.'
    readable=f'Readable synthetic text appeared in {baspasses}/8 oracle basin controls and {jointpasses}/12 joint warm tests; pilot {pilotpasses}/{pilotcalls}.'
    tracked='29 cards, narrow L1249, names unknown:75% EN/FI passes;50% FI only (fresh2/4);25% and below fail;83-card number unchanged'
    if pilotpasses:
        tracked='29 cards, narrow L1249, names unknown:historical75% EN/FI and50% FI (fresh2/4); joint-warm reused pilot '+str(pilotpasses)+'/'+str(pilotcalls)+' passes, lowest '+str(s3.get('lowest_passing_known_percent',min(r['target'] for r in s3['rows'] if r['pass_rule'])))+'%; no new fresh rung;83-card number unchanged'
    aggtable='\n'.join(f"|{r['language'].upper()} {r['arm']}|{r['existing_median']:g}|{r['joint_median']:g}|{r['median_gain']:+g}|{r['counts']}|" for r in s2['aggregate'])
    bastable='\n'.join('|'+lang.upper()+'|'+'; '.join(str(starts[r['tag']]['correct'])+'→'+str(r['correct'])+(' certified' if r['certificate'] else ' invalid') for r in b['rows'] if r['language']==lang)+'|' for lang in ('en','fi'))
    lossrows=[]
    charsplits=[]
    for lang in ('fi','en'):
        for arm in ('NONE','TRUE'):
            rr=[r for r in loss['rows'] if r['tag'].startswith(f'{lang}_25_{arm}') and r['label']=='chronological']
            lossrows.append(f"{lang.upper()} {arm} {statistics.median(r['independent_legal_log_evidence'] for r in rr):.3f}→{statistics.median(r['assignment_relaxation_upper_bound'] for r in rr):.3f}")
            charsplits.append(f"{lang.upper()} {arm} {statistics.median(r['chronological_raw_correct'] for r in rr):g}→{statistics.median(r['correct'] for r in rr):g}")
    elapsed=clock('report_clock');wd=read(R/'WORKER_DEVIATION.json')
    diagnostics=[d for r in s2['rows'] for d in r['diagnostics']]
    main_evaluations=sum(d['evaluations'] for d in diagnostics)
    main_caps=sum(d['capped'] for d in diagnostics)
    note=f'''# JOINTROUND — step1316, lane1

**{answer.split('.')[0]}.** {readable} Synthetic only; Eye untouched, no fresh gate or p83 credit. Pass≥1007/1027 plus legal all-nine exact replay satisfying cribs/ties; residuals are thereby equivalent.

Stage 0 **PASS**: known key 1027/1027, exact re-encryption; all 16 rounded table files bitwise equal and all eight selected warm counts exact. Existing FI NONE 361/367, TRUE 377/363; EN NONE 374/392, TRUE 360/380. Reused 1309 plants/tables unchanged.

|Basin,25% NONE|Actual starting correct→final correct /1027|
|---|---|
{bastable}

Lowest tested passing start: EN {b['lowest_passing_start_correct']['en']}, FI {b['lowest_passing_start_correct']['fi']}. Same 8,392,960 proposals and seed 1309001. Starts were measured without annealing; they are projections, not certified texts. Keys retain 25–29/29 names and 25–27/27 moves: this is an oracle direction test, not a general accuracy basin. FI’s ≈900 target reached only 809 after 140,000 attempts. Gate permits a pilot: 450<best raw+100 (EN 554, FI 643).

Loss split, chronological raw→same-table rounded medians: {'; '.join(charsplits)}. All eight old selected keys instead use the prefix table; raw→selected mixes tables. The marginal log-score objective factors, so Hungarian names/exhaustive legal moves already attain its global legal maximum: joint gap 0. Broader assignment-LP bounds relax the defect-two law. Chronological legal→LP medians: {'; '.join(lossrows)}. Prefix gaps: 264.963 FI, 353.631–384.163 EN. These log-score bounds are neither achievable legal gaps nor character ceilings.

Joint beam: width 16, top 64 exhaustive legal moves/letter, four alternating passes; name swaps/coupled Hungarian proposals. Score=unchanged class/physical/LM objective+4×soft log evidence; 90s/table, two native workers. Preserve a certified old warm key; otherwise prefer certification, then inherited score across both tables. Classes, ties, cribs and narrow-law legality hold; reader mismatches invalidate certification. Frozen before grades, no answer-based selection/retuning. Ideal whole-text one-hot controls return 2/2 true keys; EN 75% controls retain 3/3 exact texts. All 24 main tables finish four passes: {main_evaluations:,} evaluations, {main_caps} caps.

|25% cell|Existing median|Joint median|Gain|Joint seeds|
|---|---:|---:|---:|---|
{aggtable}

Pooled NONE/TRUE median {s2['pooled']['main']['existing']:g}→{s2['pooled']['main']['joint']:g}, gain {s2['pooled']['main']['gain']:+g}; required ≥60: {'PASS' if s2['warm_gain_rule'] else 'FAIL'}. SHUFFLED gain≤NONE, pooled/each language: {'PASS' if s2['shuffled_control_rule'] else 'FAIL'} (EN {s2['language_controls']['en']}, FI {s2['language_controls']['fi']}). Stage 3 {s3['status']}: {pilotpasses}/{pilotcalls} passes; {s3.get('reason','lowest passing rung '+str(s3.get('lowest_passing_known_percent')))}. Unrun calls are not failures; bounded failure is not exclusion.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-11 /1316|Joint legal beam→unchanged1283/1301 annealer;L1249,p29|{tracked}|8,392,960 proposals/basin call;90s/joint table;12600s total|

Start 2026-11-11T11:02:04Z; report {elapsed:.1f}s charged awake. Initial disk 92.32GiB; launches ≥6GiB; bulk only generated/tj1316. All children timed/reaped; independent physical replay {read(R/'REPLAY.json')['physical_characters']:,} characters. Deviation: helper overlap caused {wd['seconds_above_two']:.1f}s at three workers; launch guards prevent recurrence. No foreign process intervention. Ledger 1309 preserved, pending rows folded by hash, 1316 added; AGENTS/history unchanged. Receipts/commands/hashes: results/jointround_1316_20261111/BULK_MANIFEST.json.

NEXT: {nxt}
'''
    (ROOT/'notes/JOINTROUND_20261111.md').write_text(note)
    ledger=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    assert '<!-- BEGIN_TCCHRON2_1309 -->' in ledger
    marker='<!-- BEGIN_JOINTROUND_1316 -->'
    body=f'''{marker}
### JOINTROUND — step1316

|Tier|Hypothesis / expected observation|Test|Result / scope|
|---|---|---|---|
|1|Independent soft rounding causes the25% failure; joint names/moves should recover≥60 warm characters.|Exact1309 replay; additive optimum versus LP bound; fixed beam allNONE/TRUE/SHUFFLED seeds.|UNCLEAR for exclusion; {'warm criterion passes' if s2['status']=='PASS' else 'warm criterion fails'}. {answer} [Report](JOINTROUND_20261111.md).|
|1|Near-true keys reveal whether the smoother’s count can reach a repairable basin.|8 fixed-work25% NONE calls, real start controls near450/600/750/900.|{baspasses}/8 certified; lowest start EN{b['lowest_passing_start_correct']['en']}/FI{b['lowest_passing_start_correct']['fi']}; FI high rung actually809. Oracle key directions, no general accuracy threshold.|
|1|Joint legal/key-class correctness and matched wrong-tie control delimit any lift.|2 known-key soft controls;3 saved75% controls; SHUFFLED2seeds/language; independent physical replay.|Controls PASS; ≥60 rule={s2['warm_gain_rule']}; shuffled rule={s2['shuffled_control_rule']}; pilot{pilotpasses}/{pilotcalls}. No Eye fit, fresh cohort, exclusion or recovery-gate credit.|

Numerical line: joint median gains {'; '.join(r['language'].upper()+' '+r['arm']+' '+str(r['median_gain']) for r in s2['aggregate'])}; same-objective legal score gap0; pilot{s3['status']}.

Tracked row: 2026-11-11 |1316|joint legal beam→1283/1301|{tracked}|8392960proposals/call,90s/table,12600s total.

NEXT: {nxt}
<!-- END_JOINTROUND_1316 -->
'''
    if marker not in ledger:ledger+='\n\n'+body
    else:ledger=re.sub(re.escape(marker)+r'.*?<!-- END_JOINTROUND_1316 -->\n?',lambda _:body,ledger,flags=re.S)
    summary=f'''<!-- BEGIN_DAILY_STEP1316 -->
## Daily summary — November 11, 2026, step1316

We reproduced every saved quarter-known starting result before changing the practice-puzzle program.
The old rounding already gives the best legal key for its separate soft scores, so combining those scores alone cannot improve it.
Starts with450 correct letters could recover both languages when almost every true key component was retained.
The new joint search {'met' if s2['status']=='PASS' else 'missed'} the required improvement rule, and the pilot {'ran' if pilotcalls else 'was withheld by that rule'}.
The real puzzle stayed untouched, the known-letter result did not advance, and the next task is to make legal card moves part of the first soft guesses.
<!-- END_DAILY_STEP1316 -->

'''
    if '<!-- BEGIN_DAILY_STEP1316 -->' not in ledger:ledger=summary+ledger
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    dump('SUMMARY',dict(answer=answer,readable=readable,lowest_basin=b['lowest_passing_start_correct'],joint=s2['aggregate'],pilot=s3,tracked_number=tracked,next=nxt,owner_gate_credit=0,charged_awake_seconds=elapsed))
    update_map()
    dump('BULK_MANIFEST',dict(utc=utc(),commands=[PY+' -B scripts/jt1316_run.py '+s for s in ('stage0','build','basin_prepare','loss','basin','anatomy','build','joint_controls','joint_measure','pilot')]+[PY+' -B scripts/jt1316_finish.py finish'],dependencies=dict(python=sys.version,numpy=np.__version__,native='clang++ -O3 -std=c++17; no installs; unchanged1309 evaluator/binary and LM tables'),seeds=[1309001,1309002,1316001,1316002],files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],scripts=[pin(ROOT/'scripts'/n) for n in ('jt1316_run.py','jt1316_joint.cpp','jt1316_finish.py')]))
    clock('closeout_checkpoint');print(json.dumps(read(R/'SUMMARY.json')),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    elif sys.argv[1]=='fold':
        p=ROOT/'notes/IDEAS.md';p.write_text(fold_pending(p.read_text()))
    elif sys.argv[1]=='map':update_map()
