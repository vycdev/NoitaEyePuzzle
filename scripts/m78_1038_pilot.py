"""Fixed four-parent root-discrimination pilots; outputs sealed before grading."""
from m78_1038_models import *
from m78_1038_physical import physical
from m78_1038_sources import plant_text
from m78_1038_nulls import null,lcp
import statistics
def freeze():
    clock('stage2_pilot_freeze_before');assert read(R/'CONTROLS1038.json')['status']=='PASS'
    write(R/'PILOT_PROTOCOL1038.json',dict(status='FROZEN_BEFORE_PLANTS',models=KEPT,books=[56600,56601,56600,56601],source_seeds='1038200000+100*model_index+j',key_seeds='1038210000+100*model_index+j',null_seeds='1038220000+100*model_index+4*j+i,i=0..3',parents_per_candidate=4,nulls_per_parent=4,source='Unchanged1023 joined public-book windows with36openingforks/18sourcecopy constraints. Recoding is applied after source construction; no fullciphertext-mask claim.',configurations=MODELS,pass_rule='owntrue root survives>=3/4 AND (median wholewrongconfiguration killfraction>=0.8 OR nullsurvival<=4/16). Wrong configurations are the other3kept plus rawA4; each has its complete729rootdomain. Unresolved alive, never killed.',low_power_rule='ownnull survival>4/16 marksLOW_POWER; no Stage4 decode for it.',null_law='Exactly pinned1030law, no fallback, weakened invariants or redraw.',cap_seconds=30,separation='Inputs and answer files separate; all root outputs sealed before answer-file grading. One executor and shared filesystem, procedural separation only.',implementations=[pin(ROOT/'scripts'/s)for s in ['m78_1038_models.py','m78_1038_physical.py','m78_1038_sources.py','m78_1038_nulls.py','m78_1038_pilot.py']],owner_gate_credit=0,eye_payload_read=False))
    clock('stage2_pilot_frozen')
def run():
    clock('stage2_pilot_before');f=read(R/'PILOT_PROTOCOL1038.json');assert f['status']=='FROZEN_BEFORE_PLANTS'
    for p in f['implementations']:assert sha(p['path'])==p['sha256']
    jobs=[];sources=[]
    for mi,m in enumerate(KEPT):
        for j,bid in enumerate(f['books']):
            source,meta=plant_text(bid,27,1038200000+100*mi+j)
            rng=random.Random(1038210000+100*mi+j);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
            ct=physical(m,83,27,w,q,text=source)[1]
            assert set(sum(ct,[]))==set(range(83))and all(x!=y for r in ct for x,y in zip(r,r[1:]))
            assert all(lcp(ct[i],ct[k])==lcp(source[i],source[k])for i,k in itertools.combinations(range(9),2))
            ans=G/f'answers/pilot_{m}_{j}.json';write(ans,dict(model=m,w=w,q=q,text=source,ct=ct,source=meta))
            sources.append(dict(model=m,case=j,book=bid,answer=pin(ans),source=meta,labels=83,no_doubles=True,opening_forks=36))
            cribs={c:crib(c,source)for c in MODELS}
            for kind,i,child,cert in [('plant',None,ct,None)]+[('null',i,*null(ct,1038220000+100*mi+4*j+i))for i in range(4)]:
                path=G/f'inputs/pilot_{m}_{j}_{kind}{i if i is not None else ""}.json'
                write(path,dict(ciphertext=child,cribs=cribs,certificate=cert))
                jobs.append(dict(model=m,case=j,kind=kind,null=i,path=str(path),sha256=sha(path)))
    write(R/'PILOT_INPUT_SEAL1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),jobs=jobs,sources=sources,before_solver=True))
    outputs=[]
    for m in KEPT:
        ordered=[j for kind in ['null','plant']for j in jobs if j['model']==m and j['kind']==kind]
        for config in MODELS:
            clock('stage2_pilot_config',parent_candidate=m,test_configuration=config)
            packets=[packet(read(j['path'])['ciphertext'],read(j['path'])['cribs'][config])for j in ordered]
            out,call=batch('pilot_'+m+'_as_'+config,config,packets)
            assert all(o['status']=='ROOT_CENSUS'and o['words']==729 for o in out)
            outputs.append(dict(parent=m,config=config,ordered=ordered,results=out,call=call))
    write(R/'PILOT_OUTPUT_SEAL1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_answer_grading=True,outputs=[o['call']['output']for o in outputs]))
    summaries=[];independent=[]
    for m in KEPT:
        group=[o for o in outputs if o['parent']==m];own=next(o for o in group if o['config']==m);cases=[]
        for j in range(4):
            ans=read(G/f'answers/pilot_{m}_{j}.json');root=27*ans['w'][0]+ans['w'][1]
            at=next(i for i,z in enumerate(own['ordered'])if z['case']==j and z['kind']=='plant')
            wrong=[o for o in group if o['config']!=m];dead=sum(not o['results'][at]['survivor_ids']for o in wrong)
            cases.append(dict(case=j,true_root=root,true_root_survives=root in own['results'][at]['survivor_ids'],other_configurations=4,other_configurations_killed=dead,kill_fraction=dead/4,surviving_configurations=[o['config']for o in group if o['results'][at]['survivor_ids']]))
        nullresults=[o for j,o in zip(own['ordered'],own['results'])if j['kind']=='null'];ns=sum(bool(o['survivor_ids'])for o in nullresults)
        roots=sum(c['true_root_survives']for c in cases);med=statistics.median(c['kill_fraction']for c in cases)
        passed=roots>=3 and(med>=.8 or ns<=4)
        summary=dict(model=m,status='PASS'if passed else'FAIL_POWER',true_roots=roots,parents=4,median_wrong_configuration_kill=med,null_survivors=ns,null_entries=16,LOW_POWER=ns>4,cases=cases,calls=[o['call']for o in group])
        packets=[packet(read(j['path'])['ciphertext'],read(j['path'])['cribs'][m])for j in own['ordered']]
        ind,irec=batch('pilot_independent_'+m,m,packets,independent=True)
        assert all(o['status']=='ROOT_CENSUS'and o['survivor_ids']==b['survivor_ids']for o,b in zip(own['results'],ind))
        independent.append(dict(model=m,status='PASS',entries=20,call=irec));summaries.append(summary)
        write(R/'PILOT1038.json',dict(status='IN_PROGRESS',candidates=summaries,independent=independent))
    write(R/'PILOT1038.json',dict(status='COMPLETE',candidates=summaries,passing=[s['model']for s in summaries if s['status']=='PASS'],independent=independent,nulls_constructed=64,parents=16,root_calls=20,physical_root_calls=4,naming_calls=0,owner_gate_credit=0,scope='Fresh synthetic source/key draws on exposed books. Root compatibility and finite configuration discrimination, not plaintext recovery or fullEye-structure power.'))
    clock('stage2_complete',summaries=[dict(model=s['model'],status=s['status'],roots=s['true_roots'],median_kill=s['median_wrong_configuration_kill'],nulls=s['null_survivors'],LOW_POWER=s['LOW_POWER'])for s in summaries])
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
