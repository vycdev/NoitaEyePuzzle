from common import *
import stats,physical,delivery
def verify():
    p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p
def generation(stage,base,arms,n):
    clock(stage+' before generation');verify();jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms+['TB3'] for c in [False,True]]
    z=node('draw',jobs,stage,min(1800,CAP-clock(stage+' before single worker')-1200));clock(stage+' generation checkpoint');return z
def scoring(stage,qs):
    clock(stage+' before scoring');ss=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for i,q in enumerate(qs):
            s=stats.score(q);assert s['S2']==q['values']['S2'];ss.append(s);f.write(json.dumps(clean(s))+'\n')
            if (i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
    clock(stage+' scoring checkpoint');return ss
def analysis(ss,arms):
    return ({a:stats.strata([s for s in ss if s['id']==a and not s['control']]) for a in arms},{a:stats.strata([s for s in ss if s['id']==a and s['control']]) for a in arms})
def pilot():
    verify();clock('Stage3 before binding pilot32');power=read('POWER.json');arms=[a for a in ARMS if power[a]['pass']]
    if not arms:save('PILOT.json',dict(status='NOT_RUN power stop',cells={},paired_tests={},selected=[]));return
    ss=scoring('pilot',generation('pilot',199020000,arms,32));cells,nulls=analysis(ss,arms+['TB3']);tests=stats.paired(ss,arms);nt=stats.paired(ss,arms,True)
    # Family retains all three registered tests; stopped arms have p=1.
    hp=stats.holm([tests[a]['p'] if a in tests else 1 for a in ARMS])
    for a,p in zip(ARMS,hp):
        if a in tests:tests[a]['Holm_p']=p
    selected=stats.pilot_decision(cells,tests,power)
    save('PILOT.json',clean(dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,paired_tests=tests,key_shuffled_tests=nt,selected=selected,power_stopped=[a for a in ARMS if a not in arms])))
    clock('Stage3 pilot binding decision checkpoint '+str(selected))
def screen():
    verify();clock('Stage4 before fresh screen128');arms=read('PILOT.json')['selected']
    if not arms:
        save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},key_shuffled_controls={},reading='NONE',next='Test source-memory killed-support run predictions for the exact TB3 law on saved synthetic keys before proposing another mechanism.'))
        clock('Stage4 no pilot survivor; screen not run checkpoint');return
    ss=scoring('screen',generation('screen',199100000,arms,128));cells,nulls=analysis(ss,arms+['TB3'])
    for a in arms:cells[a]['reading']=stats.reading(cells[a])
    label=next((s for s in ['LEAD','WEAK'] if any(cells[a]['reading']==s for a in arms)),'NONE')
    best=max(arms,key=lambda a:(cells[a]['provisional_cohort_v5'],cells[a]['counts']['onset_corner'],cells[a]['runs64']['full']['run13'],-ARMS.index(a)))
    nxt=('Independently rebuild and replicate '+best+' under the identical frozen source/key law with simultaneous card and return-run gates.' if label!='NONE' else 'Derive a source-memory killed-support prediction for the best fixed-action local model and test its run amplitude before changing parameters.')
    save('SCREEN.json',clean(dict(status='COMPLETE128 fresh pairs per advancing idea; no256 confirmation',cells=cells,key_shuffled_controls=nulls,paired_tests=stats.paired(ss,arms),key_shuffled_tests=stats.paired(ss,arms,True),reading=label,best=best,next=nxt)))
    clock('Stage4 screen128 checkpoint '+label)
def validate():
    verify();clock('Stage5 before independent validation');oldv=load('validation199',ROOT/'results/marathon14_20261029/independent.py');n=0;groups=0;spans=0;checks=[];replays=[];io=[];maxerr=0;allss=[];attempts={}
    for stage in ['pilot','screen']:
        packet_path=GEN/(stage+'_packets.jsonl')
        if not packet_path.exists():continue
        qs=rows(packet_path);ss=rows(GEN/(stage+'_scores.jsonl'));allss+=ss;lookup={(s['id'],s['trial'],s['control']):s for s in ss};n+=len(qs);gg={}
        for q in qs:
            physical.legal(q['key']);assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for b in q['S'] for x in b);assert all(x!=y for b in q['S'] for x,y in zip(b,b[1:]));gg.setdefault(q['trial'],[]).append(q)
            for drop in [False,True]:
                z=lookup[q['id'],q['trial'],q['control']];z=z['dropped'] if drop else z;ir=stats.independent_runs(q['S'],drop);assert all(ir[k]==z[k] for k in ir)
            w=physical.block_witnesses(q);spans+=w['spans'];attempts.setdefault(q['id'],[]).extend(q['key'].get('attempts',[]))
        for g in gg.values():assert len({q['source_hash'] for q in g})==1;groups+=1
        for a in sorted({q['id'] for q in qs}):
            for c in [False,True]:
                q=next(q for q in qs if q['id']==a and q['control']==c);s=lookup[a,q['trial'],c]
                for b,p in zip(q['S'],q['pt']):assert physical.physical(q['key'],b)[0]==p
                v=oldv.measure(q,OPEN)
                for k,x in v.items():
                    assert (x is None and s[k] is None) or abs(x-s[k])<1e-9,(k,x,s[k]);maxerr=max(maxerr,abs(x-s[k]) if x is not None else 0)
                checks.append(dict(stage=stage,id=a,control=c,trial=q['trial'],physical_decode=True,independent_scalars=True,both_run_readings=True))
                if len(replays)<8:replays.append(q)
        io+=json.loads((packet_path.with_suffix(packet_path.suffix+'.IO.json')).read_text())
    if replays:
        replay=node('draw',[{k:q[k] for k in ['id','trial','control','stage']} for q in replays],'fresh_replay',600);assert replay==replays
        io+=read_io('fresh_replay')
    pins={x['path'] for x in read('protocol.json')['pins']};unpinned=[p for p in sorted(set(io)) if '/generated/' not in p and p not in pins]
    assert not unpinned,unpinned
    save('PROVENANCE.json',dict(status='PASS',runtime_reads=sorted(set(io)),unpinned=[]))
    save('VALIDATION.json',dict(status='PASS',packets=n,roundtrip_characters=n*1027,all_forward_decode_roundtrips=True,all_length_range_doubles=True,paired_source_groups=groups,all_copied_source_span_witnesses=spans,independent_packets=len(checks),checks=checks,maximum_scalar_error=maxerr,independent_run_checks=n*2,full_seed_replays=len(replays),key_attempts={a:dict(n=len(x),max=max(x,default=0),mean=statistics.mean(x) if x else None) for a,x in attempts.items()},no_unpinned_runtime_reads=True))
    (OUT/'CASES.csv').write_text(delivery.export_scores(allss));clock('Stage5 independent validation PASS checkpoint')
def read_io(name):return json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text())
if __name__=='__main__':globals()[sys.argv[1]]()
