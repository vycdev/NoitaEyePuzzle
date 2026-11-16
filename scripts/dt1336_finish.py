"""Physical replay, compact diagnosis, report, and lane-one ledger closeout."""
from dt1336_run import *
import statistics

def physical(p,k,text):
    hits=0;total=0
    for b,row in enumerate(text):
        deck=dict(enumerate(k['q']))
        for t,x in enumerate(row):
            hits+=deck[p['readers'][x]]==p['ciphertext'][b][t];total+=1
            deck={r:deck[(k['T'][x][r]+1)%p['n']]for r in range(p['n'])}
    return hits,total

def fold_pending(text):
    rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pp=pin(p);body=p.read_text();marker='<!-- FOLDED1336 '+pp['path']+' '+pp['sha256']+' -->'
        def rebase(m):
            target=m[2]
            if not target.startswith('../'):return m[0]
            dest=(p.parent/target.split('#',1)[0]).resolve()
            if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists()or not dest.is_relative_to(ROOT):return m[0]
            return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if'#'in target else'')+m[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(pp['path'])+' '+pp['sha256']+r' -->',text))
        if not already:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        rows.append(dict(**pp,already_folded=already));p.unlink()
    event('LEDGER_FOLD',dict(rows=rows));return text

def finish():
    clock('closeout_before');assert not active()
    from dt1336_compact import compact
    compact()
    from dt1336_salvage import salvage
    salvage()
    f=read(R/'FREEZE.json');pos=read(R/'POSITIVE.json')
    model_pins=[]
    for lang in('en','fi'):
        expected=next(m['native_table']for m in read(OLD/'LM.json')['models']if m['language']==lang)
        actual=pin(G/f'lm_{lang}.bin');assert actual['sha256']==expected['sha256']
        model_pins.append(dict(language=lang,actual=actual,prior_frozen=expected))
    dump('MODEL_RESTORE_CHECK',dict(status='PASS',rows=model_pins))
    if(R/'STAGE1.json').exists():
        stage=read(R/'STAGE1.json')
        stage['rows']=[r for plant in('en25','fi25')for arm in('A','B','C')if(R/f'GRADE_{plant}_{arm}.json').exists()for r in read(R/f'GRADE_{plant}_{arm}.json')['rows']]
    else:
        if pos['continue_dev']:
            rr=[r for plant in('en25','fi25')for arm in('A','B','C')if(R/f'GRADE_{plant}_{arm}.json').exists()for r in read(R/f'GRADE_{plant}_{arm}.json')['rows']]
            stage=dict(rows=rr,GO=False,decision='CAPPED_TIME',reason='Original10800s shared time limit prevented completion of all frozen calls.')
        else:stage=dict(rows=[],GO=False,decision='STOP_POSITIVE',reason='All six EN50 fixed-work controls uncertified; task rule permits diagnosis only. No25% calls or fresh cohort.')
        dump('STAGE1',stage)
    incomplete=[dict(tag=r['tag'],arm=r['arm'],proposals=r['proposals'],allocated=f['proposals_per_call'])for r in stage['rows']if r['proposals']!=f['proposals_per_call']]
    if pos['continue_dev']:
        present={(r['tag'],r['arm'])for r in stage['rows']}
        for lang in('en','fi'):
            for seed in f['seeds']:
                for arm in('A','B','C'):
                    tag=f'{lang}25_{seed}'
                    if(tag,arm)not in present:incomplete.append(dict(tag=tag,arm=arm,proposals=0,allocated=f['proposals_per_call'],status='SHARED_TIME_LIMIT_NO_OUTPUT'))
    if pos['continue_dev']and(len(stage['rows'])!=12 or incomplete):
        aa=[r for r in stage['rows']if r['arm']=='A'];stage['all_fixed_work_completed']=False
        if any(r['success']for r in aa):stage.update(GO=True,decision='GO')
        elif len(aa)==4 and all(r['proposals']==f['proposals_per_call']for r in aa):
            # Every completed frozen output contains all253 supplied letters.
            # Missing baseline outputs therefore have a conservative253 lower
            # bound, permitting a definite NO-GO without treating caps as rejects.
            ma=statistics.median(r['correct']for r in aa);bounds={}
            for arm in('B','C'):
                known={(r['language'],r['seed']):r for r in stage['rows']if r['arm']==arm and r['proposals']==f['proposals_per_call']}
                lower=[known[lang,seed]['correct']if(lang,seed)in known else 253 for lang in('en','fi')for seed in f['seeds']]
                bounds[arm]=dict(baseline_median_lower_bound=statistics.median(lower),maximum_possible_character_lift=ma-statistics.median(lower))
            stage['completion_bounds']=bounds
            stage.update(GO=False,decision='STOP'if any(b['maximum_possible_character_lift']<150 for b in bounds.values())else'CAPPED_TIME_GO_UNDETERMINED')
        else:stage.update(GO=False,decision='CAPPED_TIME_GO_UNDETERMINED')
        stage['incomplete_native_calls']=incomplete;dump('STAGE1_COMPLETION',stage)
    rows=pos['rows']+stage['rows'];replay=[]
    first=read(R/'FIRST_CERTIFICATES.json');assert first['status']=='PASS'
    firstby={(r['tag'],r['arm']):r for r in first['rows']}
    timing_checks=[]
    for r in pos['rows']:
        stem=G/'outputs'/(r['tag']+'_'+r['arm']);original=parse(stem);audit=parse(str(stem)+'_audit2')
        assert original['key']==audit['key']and original['plaintext']==audit['plaintext']and original['objective']==audit['objective'],'TIMING_REPLAY_KEY_CHANGED'
        timing_checks.append(dict(tag=r['tag'],arm=r['arm'],retained_key_text_score_identical=True))
    dump('TIMING_REPLAY_CHECKS',dict(status='PASS',rows=timing_checks,scope='Observation-only prefix replay reaches the same retained certified key as the full frozen call; no proposal or RNG changes.'))
    for p in f['inputs']+f['warm_keys']+read(R/'STAGE0.json')['restored']:assert pin(ROOT/p['path'])==p
    for p in(f['A'],f['B'],f['code'],f['binary'],f['base']):assert pin(ROOT/p['path'])==p
    assert pin(G/'base')['sha256']==pin(OG/'search')['sha256']
    for sp in sorted(R.glob('SEAL_*.json')):
        for p in read(sp)['outputs']:assert pin(ROOT/p['path'])==p
    for r in rows:
        tag=r['tag'];arm=r['arm'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));o=parse(G/'outputs'/(tag+'_'+arm))
        hit,total=physical(p,o['key'],o['plaintext']);assert hit==o['reader_hits']
        assert certificate(p,o['key'],o['plaintext'])==(hit==total)
        assert legal(o['key'],29)and not violations(o['plaintext'],p['ties'])
        replay.append(dict(tag=tag,arm=arm,hits=hit,total=total,certificate=r['certificate'],fixed_work_complete=o['proposals']==f['proposals_per_call']))
    events=[json.loads(x)for x in(R/'CHILDREN.jsonl').read_text().splitlines()];live=set();peak=0
    for e in events:
        if e['event']=='launch':live.add(e['pid']);peak=max(peak,len(live))
        elif e['event']=='reap':assert e['pid']in live;live.remove(e['pid']);assert e['reaped']and(e['returncode']==0 or e['capped'])
    assert not live and peak<=2
    dump('PHYSICAL_REPLAY',dict(status='PASS',rows=replay,characters=sum(r['total']for r in replay),peak_native_workers=peak,all_children_reaped=True,historical_pins_unchanged=True,incomplete_native_calls=incomplete,compiler_bootstrap=dict(tool_session=61230,exit_code=0,timed_and_reaped_by_exec=True),harness_repair='Initial AST helper signature TypeError was fixed before numerical checks; all scientific Stage0 checks pass.'))
    diagnosis=[]
    for r in rows:
        if r['arm']=='C':continue
        a=read(G/'answers'/(r['tag']+'.json'));details=[]
        for lev in r['levels']:
            j=lev['level'];o=parse(G/'outputs'/(r['tag']+'_'+r['arm']+'.level'+str(j)));T=lev['T']
            used=set(x for row in a['plaintext']for x in row[:T]);prefix_correct=sum(x==y for row,rr in zip(o['plaintext'],a['plaintext'])for x,y in zip(row[:T],rr[:T]))
            prefix_hits,prefix_total=physical(p,o['key'],[rr[:T]for rr in o['plaintext']])
            details.append(dict(level=j,T=T,temperature=lev['temp'],swap_acceptance=lev['swap_accepts']/lev['swap_tries']if lev['swap_tries']else None,swap_accepts=lev['swap_accepts'],swap_tries=lev['swap_tries'],best_improvements=lev['best_improvements'],true_moves_used=sum(o['key']['T'][x]==a['key']['T'][x]for x in used),used_letters=len(used),exact_moves_all=lev['moves_correct'],names_correct=lev['names_correct'],prefix_correct=prefix_correct,prefix_reader_hits=prefix_hits,prefix_total=prefix_total,full_score=lev['objective']))
        diagnosis.append(dict(tag=r['tag'],arm=r['arm'],first_physical_certificate=r['exchange']['first_certificate_proposal'],levels=details,score_gap_curve=[dict(proposals=c['proposals'],gap=c['score_gap'],correct=c['correct'])for c in r['curve']]))
    dump('DIAGNOSIS',dict(rows=diagnosis,scope='Post-answer diagnostics only; no tuning on25%, fresh validation, or family exclusion.',trace_columns='proposal,best full score,each level truncated score in ladder order; raw traces retained in ignored bulk.'))
    positive_warm=[]
    for seed in f['seeds']:
        tag=f'en50_{seed}';p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));o=read(G/'inputs'/(tag+'.warm.json'))
        positive_warm.append(dict(tag=tag,**metrics(p,o,a)))
    dump('POSITIVE_WARM',dict(rows=positive_warm,scope='Shared answer-free333/158-sweep preprocessor, evaluated only after counted outputs were sealed.'))
    pospass=pos['passes'];dev=stage['rows'];by={arm:[r for r in dev if r['arm']==arm]for arm in('A','B','C')}
    cells=[]
    for lang in('en','fi'):
        for arm in('A','B','C'):
            rr=[r for r in by[arm]if r['language']==lang]
            cells.append(dict(language=lang,arm=arm,calls=2 if pos['continue_dev']else 0,available_outputs=len(rr),passes=sum(r['success']for r in rr),correct=[r['correct']for r in rr],names=[r['names_correct']for r in rr],moves=[r['moves_correct']for r in rr],proposals=[r['proposals']for r in rr],scores=[r['objective']for r in rr],true_scores=[r['true_score']for r in rr]))
    go=stage['GO'];undetermined=stage['decision']in('CAPPED_TIME','CAPPED_TIME_GO_UNDETERMINED')
    fresh=read(R/'STAGE2.json')if(R/'STAGE2.json').exists()else dict(status='TIME_LIMIT'if go or undetermined else'SKIPPED_RULE',plants=0,nulls=0,reason='Original3h cap; see clock receipts.'if go or undetermined else'Frozen Stage1 GO did not pass.')
    if not go:dump('STAGE2',fresh)
    if undetermined:
        answer='The shared three-hour limit interrupts the frozen comparison before a GO decision can be established.'
        nxt='Complete the remaining frozen25% pilot calls before changing the solver or generating a fresh cohort.'
    elif not pos['continue_dev']:
        answer='The pilot does not establish data-length exchange power: all three arms miss the50% positive control, so the25% comparison stops under the task rule.'
        nxt='Establish50% English positive-control power at a measured fixed proposal budget before another25% data-length exchange comparison.'
    elif not go:
        answer='Data-length exchange does not cross the25% plateau under the frozen equal-work pilot; the GO rule fails.'
        nxt='Test reversible swaps of the move rows used in a supplied prefix on the same25% synthetic plants.'
    else:
        answer='Data-length exchange passes the development GO rule; fresh-cohort status is '+fresh['status']+'.'
        nxt='Complete the frozen fresh synthetic cohort before any further recovery claim.'
    elapsed=clock('report_checkpoint');summary=dict(answer=answer,decision=stage['decision'],positive_passes=pospass,positive_warm_passes=sum(r['success']for r in positive_warm),dev_cells=cells,dev_median=stage.get('median_correct'),dev_gap_closure=stage.get('gap_closure'),work=f['proposals_per_call'],replicas=len(f['selected']['ladder']),fresh=fresh,awake_seconds=elapsed,readable_search_outputs=sum(r['success']for r in rows),known_key_readable_controls=2,incomplete_native_calls=incomplete,next=nxt)
    dump('SUMMARY',summary)
    postable='\n'.join('|'+r['arm']+' / '+str(r['seed'])+'|'+str(r['correct'])+'|'+str(r['names_correct'])+'/'+str(r['moves_correct'])+'|'+f"{r['objective']:.1f} / {r['true_score']:.1f}"+'|'+str(firstby[r['tag'],r['arm']]['first_owner_certificate_proposals'])+'|'for r in pos['rows'])
    devtable='\n'.join('|'+c['language'].upper()+' '+c['arm']+'|'+str(c['correct']or('TIME CAPPED'if c['calls']else'UNRUN'))+'|'+str(c['names'])+' / '+str(c['moves'])+'|'+str(c['passes'])+'/'+str(c['calls'])+'|'for c in cells)
    rates=[]
    for j in range(len(f['selected']['ladder'])-1):
        rr=[r for r in diagnosis if r['arm']=='A'and r['tag'].startswith(('en25','fi25'))and len(r['levels'])>j];ac=sum(r['levels'][j]['swap_accepts']for r in rr);tr=sum(r['levels'][j]['swap_tries']for r in rr);rates.append(ac/tr if tr else 0)
    fullorigins=collections.Counter()
    for r in diagnosis:
        if r['arm']=='A'and r['tag'].startswith(('en25','fi25')):
            for lv in r['levels']:
                if lv['T']>=136:fullorigins[str(lv['T'])+'@'+str(lv['temperature'])]+=lv['best_improvements']
    dump('AGGREGATE',dict(scope='25% development calls only; positive controls excluded',A_swap_acceptance_by_pair=rates,A_best_improvement_origins=dict(fullorigins),dev_median=stage.get('median_correct'),dev_median_gap=stage.get('median_gap'),dev_gain=stage.get('gain'),dev_gap_closure=stage.get('gap_closure')))
    selected=f['selected']['ladder'];shortmoves=[lv['exact_moves_all']for r in diagnosis if r['arm']=='A'and r['tag'].startswith(('en25','fi25'))for lv in r['levels']if lv['T']<136]
    gaptext=', '.join(arm+': '+f'{100*v:.2f}%'for arm,v in(stage.get('gap_closure')or{}).items())
    gapmedtext=', '.join(arm+': '+f'{v:.1f}'for arm,v in(stage.get('median_gap')or{}).items())
    readable=f"Readable synthetic practice text appeared in {summary['readable_search_outputs']}/{len(rows)} search calls and both known-key controls."
    note=f'''# DATATEMPER — step1336, lane1

**{answer}** {readable} Synthetic only; no Eye read/hash/fit, fresh owner-gate credit, or change to the recovery frontier.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|---|
|2026-11-16|1336|Data-length+temperature exchange(A), temperature exchange(B),1309 annealing(C)|L1249,p29,A27; unknown names; pinned supplied readers; singleton ties|25%: {sum(r['success']for r in dev)}/{sum(c['calls']for c in cells)} certified; EN50 control A/B/C={pospass['A']}/{pospass['B']}/{pospass['C']} of2 each; historical frontier unchanged|{f['proposals_per_call']:,} local proposals/call across all replicas;2workers;10,800awake seconds total|

Stage0 **PASS**: saved1309 call reproduces warm key/count844 and the complete100,000-proposal final file bitwise. Full truncated scores exactly match1309 on20 random legal keys+truth in each language(42 comparisons); unused prefix-letter move rows do not affect the score. Known-key EN/FI round trips each recover/re-encrypt1,027characters. Tiny four-card/two-letter test enumerates144keys:300,000samples/level, four levels, total variation0.00354–0.00488<declared0.06; final binary repeats exactly. The initial harness signature error was corrected before numerical checks.

Pinned1283/1309 readers are floor(29j/27), different from the prompt's3j mod29 shorthand; preserve the pinned bank. EN50 was regenerated from public book/seed pins with matching original input SHA-256. Identical cached25% and rebuilt333/158-sweep50% warm keys feed all arms. A/B use35%name swaps,15%row replacement,50%row conjugation. Replacement has exact Hastings correction(two-transposition multiplicities); one conjugation attempt gives an illegal self-loop. C preserves original irreversible fitnames, restarts and annealing. A-versus-B isolates the ladder change; A-versus-C also changes the transition kernel.

A ladder: T=6,10,16,25,40,64,136 at temperature{f['selected']['base']:g}, then full-length temperatures{[v for T,v in selected[7:]]}; B uses the same {len(selected)} temperatures at full length. Swap log acceptance is the difference of the two keys' cross-level scores divided by their respective temperatures. Positive-only tuning first exposed disconnected short neighbours; two hotter overlap trials preceded final freeze, with no25% search/grade. The per-pair[.2,.5] overlap target was only partly met. Budget calibrated to1,000s/call(1,200s×18calls/2workers alone consumes the3h cap), equal across all arms; exchanges/archive evaluations cost additional elapsed work. Sources, ladders, inputs, seeds, solver and budget hashes are in FREEZE.json.

|EN50 arm/seed|Correct/1027|Names/29; moves/27|Full score / true score|First passing proposal|
|---|---:|---|---|---|
{postable}

The common warm starts read {[r['correct']for r in positive_warm]}/1027 characters, with {[r['reader_hits']for r in positive_warm]} physical reader hits; {sum(r['success']for r in positive_warm)}/2 certify before search. This control measures behavior from those starts, not from the25% plateau.
Native counters record physical re-encryption, which can precede98%accuracy: A/1309001 first re-encrypts at8,319 with989correct. Output-only replay archives distinct physical plaintexts to find the first full-rule pass above; it changes no frozen proposals and earns no extra seed credit.

|25% cell|Correct/1027 by seed|Names / exact moves|Certified/calls|
|---|---|---|---|
{devtable}

Each25%input supplies253letters; uncertified character counts measure the full projected text used by the score. The fixed identity move is included in all /27 move counts.

**Decision: {stage['decision']}**. Frozen GO: any A25% certification, or pooled median gain≥150characters AND≥30% median true-score-gap closure against BOTH B and C. {'Character medians '+str(stage.get('median_correct'))+'; A gains '+str(stage.get('gain'))+'. Median score gaps '+gapmedtext+'; A gap closure versus '+gaptext+'.'if dev else stage['reason']} Fresh stage: {fresh['status']}; {fresh['plants']}plants/{fresh['nulls']}nulls. Unrun tests are not failures.
{('Shared-time caps: '+str(incomplete)+'; conservative completion bounds '+str(stage.get('completion_bounds'))+'. These partial outputs are not equal-work baselines.'if incomplete else'All counted native calls completed their fixed work.')}

Diagnosis(25%only): pooled A swap acceptance in ladder order={[round(x,4)for x in rates]}. Full-score improvement counts by receiving full-length level={dict(fullorigins)}. Short-level final exact moves range {min(shortmoves)if shortmoves else 0}–{max(shortmoves)if shortmoves else 0}/27. Per-seed names/moves, first physical-certificate proposal, physical prefix agreement, true-move coverage, score gaps and eight checkpoint curves are in DIAGNOSIS/GRADE receipts. These are exposed development diagnostics. A budget-limited search is CAPPED, never a family rejection. Certification requires a legal key, independent all-nine exact re-encryption,≥1007correct and residual ciphertext-equivalence witnessed by the same key.
The full-length64↔32temperature link accepts only about0.05% of swaps; most retained improvements occur in the cold full-length replica.

[Score-gap and matching-character curves](../results/datatemper_1336_20261116/SCORE_GAPS.svg); solid/dashed lines are the two frozen seeds.

Start2026-11-16T18:58:50Z; report at{elapsed:.1f}charged awake seconds; initial disk115.20GiB; every launch≥6GiB. All children reaped, peak{peak}native workers; physical replay checks{sum(r['total']for r in replay):,}characters. Own bulk/temp/cache only generated/dt1336; historical pins and AGENTS unchanged. Compact receipts and regeneration manifest: results/datatemper_1336_20261116/.

NEXT: {nxt}
'''
    (ROOT/'notes/DATATEMPER_20261116.md').write_text(note)
    ledger=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    marker='<!-- BEGIN_DATATEMPER_1336 -->'
    block=f'''{marker}
## Step1336 — DATATEMPER

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-16 /1336-CORRECT|Truncated message scores and stationary exchange preserve the exact practice-puzzle objective.|PASS: bitwise1309 replay;42full-score keys;2×1027known-key characters;144-key tiny enumeration, maxTV0.00488<0.06. [Report](DATATEMPER_20261116.md).|
|2026-11-16 /1336-POWER|Short-prefix replicas can exchange useful keys with full-text replicas at equal total work.|UNCLEAR / {stage['decision']}: EN50 A/B/C={pospass['A']}/{pospass['B']}/{pospass['C']}of2 each;25% A/B/C={sum(r['success']for r in by['A'])}/{sum(r['success']for r in by['B'])}/{sum(r['success']for r in by['C'])}of{len(by['A'])}each;{f['proposals_per_call']:,}proposals/call,{len(selected)}replicas. Caps UNKNOWN for exclusion; no Eye/fresh gate credit.|
|2026-11-16 /1336-DIAG|Known prefix dependency and full-score checkpoint curves identify transport bottlenecks.|Post-answer diagnosis only: per-pair swaps, exact moves, prefix coverage, first certificate and score gaps retained; fresh={fresh['status']}. Historical recovery number unchanged.|

NEXT: {nxt}
<!-- END_DATATEMPER_1336 -->
'''
    daily=f'''<!-- BEGIN_DAILY_STEP1336 -->
## Daily summary — November 16, 2026, step 1336

We built a practice-puzzle search whose copies exchange keys while reading different amounts of text.
It reproduced the saved search exactly and passed the small exhaustive sampling and full-size known-answer checks.
The six half-known English runs returned {sum(pospass.values())} certified answers, and the quarter-known comparison returned {sum(r['success']for r in dev)} in {sum(c['calls']for c in cells)} scheduled runs.
{('The time limit stopped the comparison before a GO decision'if undetermined else'The frozen pilot rule led to '+('stopping before fresh tests'if not go else'a fresh-test status of '+fresh['status'].lower().replace('_',' ')))}, and the tracked recovery result did not advance.
The real puzzle stayed untouched, and the next task is to {nxt[0].lower()+nxt[1:]}
<!-- END_DAILY_STEP1336 -->

'''
    if marker in ledger:ledger=re.sub(r'<!-- BEGIN_DATATEMPER_1336 -->.*?<!-- END_DATATEMPER_1336 -->',lambda _:block.rstrip(),ledger,flags=re.S)
    else:ledger=block+'\n'+ledger
    ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1336 -->.*?<!-- END_DAILY_STEP1336 -->\s*','',ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(daily+ledger)
    mp=ROOT/'data/research-map.json';data=read(mp)
    for node in data['nodes']:
        if node['id']not in('deck-shuffles','tc-k0-unpowered-1234'):continue
        if 'Step1336 DATATEMPER:'not in node['observed']:
            node['observed']+=f" Step1336 DATATEMPER: exact replay/tiny sampler PASS; EN50 A/B/C={pospass['A']}/{pospass['B']}/{pospass['C']}of2;25% total{sum(r['success']for r in dev)}/{len(dev)};{stage['decision']}."
            node['limits']+=' Step1336 uses reused synthetic p29 plants and supplied prefixes; no owner-gate or Eye credit. Capped searches do not exclude this family.'
        node['next']=nxt
        if not any(e['path']=='notes/DATATEMPER_20261116.md'for e in node['evidence']):node['evidence'].append(dict(label='DATATEMPER1336 fixed-work exchange pilot',path='notes/DATATEMPER_20261116.md'))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    index=G/'BULK_INDEX.json';files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p!=index and p.relative_to(G).parts[0]not in('tmp','cache')];write(index,dict(files=files))
    dump('BULK_MANIFEST',dict(scope='Scientific inputs, outputs, sources, binaries and plot; temporary logs and caches excluded.',sha256_size_index=pin(index),file_count=len(files),total_bytes=sum(p['bytes']for p in files),regeneration=['mkdir -p generated/dt1336/{tmp,cache,inputs,answers,outputs}','cp generated/tc1309/search.cpp generated/dt1336/base.cpp','cp generated/tc1309/search generated/dt1336/base','clang++ -O3 -std=c++17 scripts/dt1336_exchange.cpp -o generated/dt1336/exchange',PY+' -B scripts/dt1336_run.py stage0',PY+' -B scripts/dt1336_run.py tune',PY+' -B scripts/dt1336_hot_tune.py',PY+' -B scripts/dt1336_run.py pilot',PY+' -B scripts/dt1336_firstcert.py',PY+' -B scripts/dt1336_run.py dev # only if POSITIVE.continue_dev',PY+' -B scripts/dt1336_plot.py',PY+' -B scripts/dt1336_finish.py'],dependencies='Python3.12,numpy,scipy,matplotlib(for plots);clang++17; pinned public1283 source and1309 synthetic plants/tables; no new corpus downloads',seeds=f['seeds']))
    clock('closeout_checkpoint');print(json.dumps(summary),flush=True)

if __name__=='__main__':finish()
