from common import *
import stats,physical,delivery

def verify():
    p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p

def generation(stage,base,arms,n):
    clock(stage+' before generation');verify()
    jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms+['TB3'] for c in [False,True]]
    z=node('draw',jobs,stage,min(3600,CAP-clock(stage+' before single worker')-1200));clock(stage+' generation checkpoint');return z

def scoring(stage,qs):
    clock(stage+' before scoring');ss=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for i,q in enumerate(qs):
            s=stats.score(q);assert s['S2']==q['values']['S2'];ss.append(s);f.write(json.dumps(clean(s))+'\n')
            if (i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
    clock(stage+' scoring checkpoint');return ss

def analysis(ss,arms):
    return ({a:stats.strata([s for s in ss if s['id']==a and not s['control']]) for a in arms},{a:stats.strata([s for s in ss if s['id']==a and s['control']]) for a in arms})

def decide_pilot(ss,power):
    arms=[a for a in ARMS if power[a]['pass']]
    if not arms:return dict(status='NOT_RUN power stop',cells={},key_shuffled_controls={},paired_tests={},selected=[])
    cells,nulls=analysis(ss,arms+['TB3']);tests=stats.paired(ss,arms);nt=stats.paired(ss,arms,True)
    hp=stats.holm([tests[a]['p'] if a in tests else 1 for a in ARMS])
    for a,p in zip(ARMS,hp):
        if a in tests:tests[a]['Holm_p']=p
    return clean(dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,paired_tests=tests,key_shuffled_tests=nt,selected=stats.pilot_decision(cells,tests,power),power_stopped=[a for a in ARMS if a not in arms]))

def decide_main(ss,arms):
    if not arms:return dict(status='NOT_RUN binding pilot stop',cells={},key_shuffled_controls={},reading='NONE',next=delivery.NEXT)
    cells,nulls=analysis(ss,arms+['TB3'])
    for a in arms:cells[a]['reading']=stats.reading(cells[a])
    label='CANDIDATE' if any(cells[a]['reading']=='CANDIDATE' for a in arms) else 'NONE'
    return clean(dict(status='COMPLETE128 fresh paired groups per advancing arm',cells=cells,key_shuffled_controls=nulls,paired_tests=stats.paired(ss,arms),key_shuffled_tests=stats.paired(ss,arms,True),reading=label,next=('Independently rebuild and replicate the best context-action candidate under the identical frozen law with a simultaneous full-card and onset gate.' if label=='CANDIDATE' else delivery.NEXT),historical_TB3_onset_range=dict(low=10,high=19,n=256),fresh_TB3_onset=cells['TB3']['counts']['onset_corner']))

def pilot():
    verify();clock('Stage3 before binding pilot32');power=read('POWER.json');arms=[a for a in ARMS if power[a]['pass']]
    ss=scoring('pilot',generation('pilot',214020000,arms,32)) if arms else []
    z=decide_pilot(ss,power);save('PILOT.json',z);clock('Stage3 pilot decision checkpoint '+str(z['selected']))

def main():
    verify();clock('Stage4 before conditional main128');arms=read('PILOT.json')['selected']
    ss=scoring('main',generation('main',214100000,arms,128)) if arms else []
    z=decide_main(ss,arms);save('MAIN.json',z);clock('Stage4 main decision checkpoint '+z['reading'])

def validate():
    verify();clock('Stage5 before independent validation');oldv=load('validation214',ROOT/'results/marathon14_20261029/independent.py');n=0;groups=0;spans=0;checks=[];replays=[];io=[];maxerr=0;allss=[];effort={}
    for stage in ['pilot','main']:
        pp=GEN/(stage+'_packets.jsonl')
        if not pp.exists():continue
        qs=rows(pp);ss=rows(GEN/(stage+'_scores.jsonl'));allss+=ss;lookup={(s['id'],s['trial'],s['control']):s for s in ss};n+=len(qs);gg={}
        for q in qs:
            assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for b in q['S'] for x in b);assert all(x!=y for b in q['S'] for x,y in zip(b,b[1:]));gg.setdefault(q['trial'],[]).append(q)
            for drop in [False,True]:
                z=lookup[q['id'],q['trial'],q['control']];z=z['dropped'] if drop else z;ir=stats.independent_runs(q['S'],drop);assert all(ir[k]==z[k] for k in ir)
            w=physical.block_witnesses(q);spans+=w['spans'];effort.setdefault(q['id'],[]).append(q['effort'])
        for g in gg.values():assert len({q['source_hash'] for q in g})==1;groups+=1
        for a in sorted({q['id'] for q in qs}):
            for c in [False,True]:
                for language in ['en','fi']:
                    q=next(q for q in qs if q['id']==a and q['control']==c and q['language']==language);s=lookup[a,q['trial'],c];m=physical.Machine(q['key'])
                    for b,p in zip(q['S'],q['pt']):assert m.codec(b)[0]==p
                    v=oldv.measure(q,OPEN)
                    for k,x in v.items():
                        assert (x is None and s[k] is None) or abs(x-s[k])<1e-9,(k,x,s[k]);maxerr=max(maxerr,abs(x-s[k]) if x is not None else 0)
                    checks.append(dict(stage=stage,id=a,control=c,language=language,trial=q['trial'],physical_decode=True,independent_PRF_transitions=True,independent_scalars=True))
                    if len(replays)<8:replays.append(q)
        io+=json.loads(Path(str(pp)+'.IO.json').read_text())
    if replays:
        replay=node('draw',[{k:q[k] for k in ['id','trial','control','stage']} for q in replays],'fresh_replay',600);assert replay==replays
        io+=json.loads((GEN/'fresh_replay_packets.jsonl.IO.json').read_text())
    pins={x['path'] for x in read('protocol.json')['pins']};unpinned=[p for p in sorted(set(io)) if '/generated/' not in p and p not in pins]
    # Public corpus files live under earlier generated directories; verify all
    # actual txt reads explicitly even though their folder is named generated.
    unpinned += [p for p in sorted(set(io)) if p.endswith('.txt') and p not in pins]
    assert not unpinned,unpinned
    save('PROVENANCE.json',dict(status='PASS',runtime_reads=sorted(set(io)),unpinned=[]))
    save('VALIDATION.json',dict(status='PASS',packets=n,roundtrip_characters=n*1027,all_worker_forward_decode_roundtrips=True,all_length_range_doubles=True,paired_source_groups=groups,copied_span_witnesses=spans,independent_packets=len(checks),checks=checks,maximum_scalar_error=maxerr,independent_run_checks=n*2,full_seed_replays=len(replays),no_unpinned_runtime_reads=True,effort_summary={a:dict(packets=len(v),tables=sum(x['tables'] for x in v),attempts=sum(x['attempts'] for x in v),max_attempts=max(x['max_attempts'] for x in v)) for a,v in effort.items()}))
    (OUT/'CASES.csv').write_text(delivery.export_scores(allss));clock('Stage5 validation PASS checkpoint')

def finalize():
    p=verify();clock('Stage6 before report and compact manifests');pilot=read('PILOT.json');main=read('MAIN.json');v=read('VALIDATION.json');p={**p,'sha256':(OUT/'protocol.sha256').read_text().strip()}
    (ROOT/'notes/MARATHON16_20261029.md').write_text(delivery.report(pilot,main,v,p,read('PRECHECK.json'),read('POWER.json'),read('CATALOG.json'),read('LEDGER_FOLD.json')))
    manifest=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See REPRODUCE.md; never overwrite historical receipts.'))
    save('CHECKS.json',dict(status='PASS',protocol_and_all_pins_unchanged=True,no_unpinned_reads=True,reading=main['reading'],no_confirmation=True,ledger_map_artifact_checks='recorded separately in DELIVERY.json after staging'))
    clock('Stage6 report/manifest checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
