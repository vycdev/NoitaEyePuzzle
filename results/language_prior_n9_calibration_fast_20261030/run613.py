"""Serial synthetic-only A selection, post-selection B2 sealing, and pooled grading."""
from sampling547 import *
from scoring547 import rescore
from finalize613 import *
from validate613 import canonical_tsv,canonical_cat,verify_old
OLD=REPO/'results/language_prior_n9_calibration_20261030'

def verify_science():
    p=read('PROTOCOL.json')
    for name,pin in read('EXECUTION_FREEZE.json')['code_sha256'].items():assert digest(ROOT/name)==pin,(name,'execution drift')
    for name,pin in p['frozen_science_sha256'].items():assert digest(ROOT/name)==pin,(name,'science drift')
    assert digest(ROOT/'generated/language_model.json')==p['model_sha256']
    if (ROOT/'FAST_BUILD.json').exists():assert digest(ROOT/'generated/enumerate_fast613')==read('FAST_BUILD.json')['binary_sha256']

def collect():
    clock('calibration_before');verify_science();assert read('EQUALITY.json')['status']=='PASS' and read('SPEED.json')['status']=='PASS'
    deadline=read('START.json')['monotonic']+12600
    save('COLLECTION_LIMIT.json',dict(deadline_monotonic=deadline))
    selected=[];candidates=[];seals={};spotchecks=[];i=0
    while len(selected)<52 and time.monotonic()<deadline:
        clock('candidate_before');tag=613100000+i;beg=time.monotonic();stem=make_synthetic(tag,13,'POS')
        try:select(stem,False)
        except TimeoutError as e:
            candidates.append(dict(stem=stem,tag=tag,complete=False,keep=False,reason='incomplete_reserved_cutoff',packet_total_seconds=time.monotonic()-beg,partial_stats=read(f'generated/solver/{stem}.partial_stats.json'),blocker=str(e)));break
        shutil.copyfile(ROOT/f'generated/solver/{stem}.output.json',ROOT/f'generated/solver/{stem}.A_snapshot.json')
        seals[stem]=dict(input=digest(ROOT/f'generated/solver/{stem}.input.json'),output=digest(ROOT/f'generated/solver/{stem}.A_snapshot.json'),catalogue=digest(ROOT/f'generated/solver/{stem}.catalogue.json'),checkpoint=clock('A_sealed_before_selection'))
        save('A_SEALS.json',dict(files=seals))
        row=tie_grade(stem);tie=row['tie'];assert set(read(f'generated/solver/{stem}.output.json')['arms'])=={'A'}
        reason='material_tie' if tie['material'] else 'strict_A_miss' if tie['strict_miss'] else 'untied' if tie['width']==1 else 'nonmaterial_tie'
        if tie['material']:selected.append(stem)
        ans=read(f'generated/evaluator/{stem}.answer.json');stats=read(f'generated/solver/{stem}.catalogue.json')['stats']
        candidates.append(dict(stem=stem,tag=tag,source='POS',complete=True,keep=tie['material'],reason=reason,tie=tie,source_rejection_attempts=ans['attempts'],packet_wall_seconds=stats['seconds'],packet_total_seconds=time.monotonic()-beg,classes=row['classes']))
        i+=1
        if i%8==0:
            if deadline-time.monotonic()>270.462+read('SPEED.json')['T_median_seconds']:
                inp=ROOT/f'generated/solver/{stem}.native';target=ROOT/f'generated/solver/{stem}.original531.tsv';clock('spotcheck_before')
                p=subprocess.run([str(ROOT/'generated/enumerate_n9_531'),str(inp),str(target)],capture_output=True,text=True,check=True,timeout=max(1,deadline-time.monotonic()))
                st=json.loads(p.stderr);equal=canonical_tsv(target)==canonical_cat(ROOT/f'generated/solver/{stem}.catalogue.json')
                spotchecks.append(dict(packet=i,stem=stem,equal=equal,stats=st,sha256=digest(target),checkpoint=clock('spotcheck_checkpoint')))
                save('SPOTCHECKS.json',dict(rows=spotchecks));assert equal,('FAILED_CONTROL_spotcheck',stem)
            else:
                spotchecks.append(dict(packet=i,stem=stem,status='SKIPPED_RESERVED_CUTOFF',remaining_seconds=deadline-time.monotonic()));save('SPOTCHECKS.json',dict(rows=spotchecks))
        save('STAGE2_SELECTION.json',dict(selected=selected,candidates=candidates,complete_packets=i,attempted_packets=len(candidates),material_ties=len(selected),checkpoint=clock('selection_checkpoint')))
        print(f'packet={i} newties={len(selected)} pooled={8+len(selected)} reason={reason} width={tie["width"]} seconds={stats["seconds"]}',flush=True)
    save('STAGE2_SELECTION.json',dict(selected=selected,candidates=candidates,complete_packets=sum(c['complete'] for c in candidates),attempted_packets=len(candidates),material_ties=len(selected),stop_reason='52_new_ties' if len(selected)==52 else 'reserved_cutoff',checkpoint=clock('collection_checkpoint')))
    (ROOT/'COLLECTION_LIMIT.json').unlink()
    before=time.monotonic()
    for stem in selected:rescore(stem)
    save('B2_TIMING.json',dict(ties=len(selected),seconds=time.monotonic()-before))
    files={}
    for c in candidates:
        for suffix in (['input','output','catalogue','A_snapshot'] if c['complete'] else ['input','partial_stats']):
            name=f'generated/solver/{c["stem"]}.{suffix}.json';files[name]=digest(ROOT/name)
    for name in ['STAGE2_SELECTION.json','A_SEALS.json']:files[name]=digest(ROOT/name)
    save('STAGE2_SEAL.json',dict(files=files,protocol_sha256=digest(ROOT/'PROTOCOL.json'),checkpoint=clock('all_A_B2_sealed_before_grading')))
    print('All fresh A/B2 outputs sealed; B2 outcomes not yet graded',flush=True)

def diagnostic(stem):
    g=tie_grade(stem);out=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json');truth=list(canon(x for b in ans['plaintext'] for x in b));rows=out['rows']
    maximum=max(Q(r['A_weight']) for r in rows);top=[r for r in rows if Q(r['A_weight'])==maximum]
    tr=next(r for r in rows if r['plaintext']==truth);best=max(r['B2_log2'] for r in rows if r['B2_log2'] is not None);chosen=next(r for r in rows if r['B2_log2']==best)
    margin=tr['B2_log2']-max(r['B2_log2'] for r in top if r is not tr)
    return dict(stem=stem,width=len(top),win=chosen is tr,margin_bits=margin,posterior_gain_bits=g['gain_bits'],grade=g)

def describe(xs):return dict(mean=statistics.mean(xs),quantiles=np.quantile(xs,[0,.25,.5,.75,1]).tolist()) if xs else dict(mean=None,quantiles=None)

def summarize(rows,complete,attempted,times,reason_counts):
    n=len(rows);wins=sum(r['win'] for r in rows);widths=[r['width'] for r in rows];chance=sum((Q(1,w) for w in widths),Q(0));p=Q(wins,n)
    return dict(n=n,packets_complete=complete,packets_attempted=attempted,tie_rate=n/complete,reason_counts=reason_counts,width_schedule=widths,width_counts=dict(collections.Counter(widths)),wins=wins,chance_expected=float(chance),chance_expected_exact=str(chance),chance_rate=float(chance/n),chance_rate_exact=str(chance/n),p_value=float(pb_tail(widths,wins)),exact_p_value=str(pb_tail(widths,wins)),p_hat=float(p),p_hat_exact=str(p),interval95=clopper_pearson(wins,n),margin_bits=describe([r['margin_bits'] for r in rows]),posterior_gain_bits=describe([r['posterior_gain_bits'] for r in rows]),packet_total_seconds=describe(times),rows=rows)

def power_for(s):
    p=Q(s['p_hat_exact']);lo=s['interval95']['conservative_lower'];sec=s['packet_total_seconds']['mean']/s['tie_rate'];ws=s['width_schedule']
    return dict(width_schedule=ws,p_hat=str(p),lower_p=lo,chance_rate_exact=s['chance_rate_exact'],seconds_per_tie=sec,plugin=minimum_power(ws,p,sec),lower=minimum_power(ws,Q(lo),sec),checkpoint=clock('power_checkpoint'))

def grade_all():
    clock('grading_before');verify_science()
    for name,pin in read('STAGE2_SEAL.json')['files'].items():assert digest(ROOT/name)==pin
    selection=read('STAGE2_SELECTION.json');freshrows=[diagnostic(s) for s in selection['selected']];old=json.loads((OLD/'STAGE3.json').read_text());oldrows=old['rows']
    cs=[c for c in selection['candidates'] if c['complete']];times=[c['packet_total_seconds'] for c in cs];reasons=dict(collections.Counter(c['reason'] for c in selection['candidates']))
    fresh=summarize(freshrows,len(cs),len(selection['candidates']),times,reasons)
    pooled=summarize(oldrows+freshrows,24+len(cs),25+len(selection['candidates']),times,dict(collections.Counter(reasons)+collections.Counter(old['reason_counts'])))
    s=dict(fresh=fresh,pooled=pooled,N7_reference=dict(ties=40,packets=88,wins=26,width_counts={'2':36,'3':4},chance_expected='58/3',mean_margin_bits=.645841173,mean_posterior_bits=.219582628),checkpoint=clock('grading_checkpoint'))
    save('STAGE3.json',s);power=dict(fresh=power_for(fresh),pooled=power_for(pooled));save('POWER.json',power)
    d=dict(control=True,ties=pooled['n'],power=power['pooled']);v=finalize(d)
    print(json.dumps(dict(verdict=v,fresh_ties=fresh['n'],pooled_ties=pooled['n'],wins=pooled['wins'],p_hat=pooled['p_hat'],interval=pooled['interval95'],margin=pooled['margin_bits'],plugin=power['pooled']['plugin'])),flush=True)

if __name__=='__main__':
    try:
        if not (ROOT/'PRIORITY.json').exists():
            try:save('PRIORITY.json',dict(nice=os.nice(10),workers=1))
            except PermissionError:save('PRIORITY.json',dict(nice_adjustment='sandbox denied; one worker retained'))
        globals()[sys.argv[1]]()
    except Exception as e:
        save('FAILURE.json',dict(reason=repr(e),checkpoint=clock('failure_checkpoint')));finalize(dict(control=False));raise
