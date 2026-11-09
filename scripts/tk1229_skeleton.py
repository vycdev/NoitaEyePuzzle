"""Separately frozen removal of complete S3 clauses 10 and 11."""
from tk1229_closure import *
WS=[w for i,w in enumerate(W) if i not in (10,11)]
def freeze():
    clock('stage3a_freeze',True);assert read(R/'ORACLE1229.json')['status']=='PASS';assert not read(R/'PILOT1229.json')['POWERED']
    dump('SKEL_FREEZE1229',dict(utc=utc(),code=[pin(ROOT/p) for p in ['scripts/tk1229_common.py','scripts/tk1229_model.py','scripts/tk1229_closure.py','scripts/tk1229_decoder.py','scripts/tk1229_skeleton.py']],source=pin(R/'SOURCES1229.json'),Eye=read(ROOT/'results/nearcopy_1227_20261109/PINS1227.json')['Eye_inherited_seal'],windows=WS,removed_zero_based=[10,11],pools=POOLS,actual_calls='One structural exact-minimum call per pool on the framed Eye, only this16window skeleton. No full18window Eye call, no parents, no unknown-key Eye decode.',actual_cap_seconds_per_pool=900,optimal_set_count_cap=1,if_zero='Two fresh synthetic plants EN/FI and one matched null; pinned joint decoder900s/case, at most2workers, outputs all sealed before grading. Supplied-key and fault controls first. This pilot grants no owner-gate credit.',seeds=dict(plants=[4123500100,4123500101],null=4123500200),power='Main pilot UNPOWERED; no FIT_FEW/FIT_MANY/NULLLIKE label. Tail exact equality-law statements remain conditional, not a full TC cipher exclusion.'))
    checkpoint('stage3a sixteen-window Eye structural freeze')
def actual():
    pushed('SKEL_FREEZE1229');clock('stage3a_actual',True);ep=read(R/'SKEL_FREEZE1229.json')['Eye'];p=Path(ep['path']);assert pin(p)==ep
    obj=read(p);ct=obj.get('ciphertext',obj.get('ct'));assert list(map(len,ct))==L
    write(G/'inputs/skeleton_Eye.json',dict(ciphertext=ct));obs=observations(ct,WS);rows=[]
    for pool in ['P_S3','P_ALL']:
        clock('stage3a_'+pool,True);r=solve(obs,POOLS[pool],900,windows=WS)
        if r.get('V') is not None:
            witness=audit(obs,r['V'],WS,need_witness=True,color_cap=30);assert 'assignment' in witness
            wp=G/f'outputs/skeleton_{pool}_witness.json';write(wp,witness);r['witness']=pin(wp)
        write(G/f'outputs/skeleton_{pool}.json',r)
        rows.append({k:v for k,v in r.items() if k not in ('cores','certificates')}|dict(pool=pool,full=pin(G/f'outputs/skeleton_{pool}.json')))
        dump('SKEL_ACTUAL1229',dict(utc=utc(),rows=rows,Eye_input=pin(G/'inputs/skeleton_Eye.json'),label=None,readable=False))
        print('skeleton',pool,r['status'],r['lower'],r['upper'],r['seconds'],flush=True)
    checkpoint('stage3a sixteen-window Eye minimum results')
def pilot():
    from tk1229_decoder import build,controls,call,make_null
    from concurrent.futures import ThreadPoolExecutor
    pushed('SKEL_FREEZE1229');rows=read(R/'SKEL_ACTUAL1229.json')['rows']
    if not any(r['k_min']==0 for r in rows):
        dump('SKEL_PILOT1229',dict(utc=utc(),status='NOT_APPLICABLE_NONZERO_MINIMUM',rows=[]));checkpoint('stage3a no zero-release decoder pilot');return
    clock('stage3a_pilot',True);build();controls(WS);packets=[]
    for i,lang in enumerate(['EN','FI']):
        ct,a,_=plant(lang,4123500100+i,0,windows=WS);write(G/f'inputs/skel_pilot{i}_raw.json',dict(ciphertext=ct));write(G/f'answers/skel_pilot{i}.json',a);packets.append(dict(ciphertext=ct))
    nc,cert=make_null(packets[0]['ciphertext'],WS,4123500200);packets.append(dict(ciphertext=nc))
    write(G/'inputs/skel_pilot_null_raw.json',packets[-1]);dump('SKEL_PILOT_INPUT1229',dict(utc=utc(),plants=[pin(G/f'inputs/skel_pilot{i}_raw.json') for i in range(2)],null=pin(G/'inputs/skel_pilot_null_raw.json'),null_certificate=cert))
    with ThreadPoolExecutor(max_workers=2) as ex:
        tasks=[ex.submit(call,'skel_pilot_'+str(i),p,WS,900) for i,p in enumerate(packets)];outputs=[f.result() for f in tasks]
    dump('SKEL_PILOT_SEAL1229',dict(utc=utc(),rows=[r for o,r in outputs],answers_not_opened=True));checkpoint('stage3a all synthetic decoder outputs sealed')
    grades=[]
    for i,(out,row) in enumerate(outputs):
        if i<2:
            a=read(G/f'answers/skel_pilot{i}.json');correct=sum(x==y for r,s in zip(out['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(r,s)) if out['keys'] else None
            grades.append(row|dict(language=['EN','FI'][i],correct_characters=correct,total=1027,success=correct is not None and correct>=1007))
        else:grades.append(row|dict(null=True,readable=False if not out['keys'] else None))
    dump('SKEL_PILOT1229',dict(utc=utc(),status='COMPLETE',rows=grades,owner_gate_credit=0,Eye_R_calls=0))
    checkpoint('stage3a synthetic sixteen-window decoder pilot graded')
if __name__=='__main__':globals()[sys.argv[1]]()
