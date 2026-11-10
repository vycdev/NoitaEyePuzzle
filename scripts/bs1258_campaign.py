"""Frozen synthetic supplied-text ladder, output seals preceding grading."""
from bs1258_controls import score
from bs1258_soft import *
from bs1258_replay import replay

ORDER=read(ROOT/'results/swapcegar_1255_20261110/FREEZE1255.json')['letter_order']


def launch(tag,d,cap):
    clock('before_'+tag)
    assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+600,'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log')
    assert not ip.exists() and not op.exists();write(ip,d);start=time.monotonic()
    with log.open('w') as fd:
        child=subprocess.Popen([PY,'-B','scripts/bs1258_campaign.py','worker',str(ip),str(op),str(cap-2)],stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN1258',dict(event='start',tag=tag,pid=child.pid,cap=cap))
        killed=False
        try:
            while True:
                try:rc=child.wait(timeout=min(25,max(.001,cap-(time.monotonic()-start))));break
                except subprocess.TimeoutExpired:
                    if time.monotonic()-start>=cap:raise
                    print('RUNNING',tag,round(time.monotonic()-start,1),flush=True)
        except subprocess.TimeoutExpired:
            child.kill();rc=child.wait();killed=True
            if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
            write(op,dict(status='FOREGROUND_CAP',valid=False,seconds=time.monotonic()-start))
    event('CHILDREN1258',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,killed=killed))
    assert rc==0 or killed,(tag,log.read_text()[-4000:])
    out=read(op)
    if out.get('key'):replay(d['packet'],out['key'])
    arr=Path(str(op)+'.npz')
    return dict(tag=tag,input=pin(ip),output=pin(op),tables=pin(arr) if arr.exists() else None,
        seconds=time.monotonic()-start,status=out['status'],certified=bool(out.get('key')))


def worker(ip,op,cap):
    start=time.monotonic();d=read(ip);p=d['packet'];softcap=min(cap/2,150 if cap<400 else 300)
    H,w,S,meta=fit(p,d['B'],d['fixed'],softcap,d['seed'],max_iterations=180,warm_iterations=60)
    np.savez_compressed(str(op)+'.npz',H=H,w=w,S=S)
    write(str(op)+'.soft.json',meta)
    out=convert(p,H,w,d['fixed'],B=d['B'],seconds=min(300,max(.001,cap-(time.monotonic()-start)-1)))
    out.update(seconds=time.monotonic()-start,soft=meta,valid=bool(out.get('key')))
    write(op,out)


def anatomy(p,key,H,S,unknown):
    # Count touches on planted paths; grades are after seals and never fed back.
    n=p['n'];rs=readers(n,p['a']);touch=np.zeros(n,dtype=int);bybody=np.zeros((len(p['crib']),n),dtype=int)
    for b,row in enumerate(p['crib']):
        for t,a in enumerate(row):
            v=rs[a];seen=set()
            for z in reversed(row[:t]):
                v=key['T'][z][v];touch[v]+=1;seen.add(v);v=key['B'][v]
            for v in seen:bybody[b,v]+=1
    probs=H/np.maximum(H.sum(1,keepdims=True),1e-250)
    ent=-(probs*np.log(np.maximum(probs,1e-250))).sum(1)/math.log(n)
    rank=np.argmax(H,axis=1);order=np.sort(H,axis=1)
    rows=[dict(row=i,top=int(rank[i]),truth=key['B'][i],correct=int(rank[i])==key['B'][i],
        normalized_entropy=float(ent[i]),confidence=float(H[i].max()),margin=float(order[i,-1]-order[i,-2]),
        path_touches=int(touch[i]),observations_touching=int(bybody[:,i].sum())) for i in range(n)]
    return dict(B_rows=rows,flat_entropy_ge_095=sum(ent>=.95),untouched_rows=int(np.sum(touch==0)),
        moved=score(p,key,S,H,unknown),scope='Planted-path touch counts count all backward emission walks, not independent observations; no solver feedback.')


def rung(name,k=None,unknownB=False,swaps_supplied=False,cohort=False):
    clock('stage_'+name);jobs=[];caps=600 if unknownB else 300
    languages=['EN','FI','EN','FI'] if cohort else ['EN','FI']
    offset={'k8':8000,'k16':16001,'Bonly':30000,'joint':40000,'cohort':50000}[name]
    for i,lang in enumerate(languages):
        seed=1258001000000+offset+i;tag=name+'_'+lang+str(i)
        p,a=plant(lang,seed,2);ap=G/'answers'/(tag+'.json');write(ap,a)
        hidden=ORDER[:k] if k is not None else list(range(26))
        fixed=a['key']['T'] if swaps_supplied else [None if j in hidden else row for j,row in enumerate(a['key']['T'])]
        d=dict(packet=p,B=None if unknownB else a['key']['B'],fixed=fixed,seed=seed)
        jobs.append(dict(tag=tag,kind='plant',d=d,answer=pin(ap),unknown=[j for j,r in enumerate(fixed) if r is None]))
        if cohort:
            if i<2:
                bad,recipe=matched_null(p,seed+900000)
                jobs.append(dict(tag=tag+'_null',kind='null',d=dict(d,packet=bad),recipe=recipe,answer=pin(ap),unknown=hidden))
        else:
            text=[row[:] for row in p['crib']];rng=random.Random(seed+700000)
            for row in text:rng.shuffle(row)
            bad=dict(p,crib=text,copies=[])
            jobs.append(dict(tag=tag+'_shuffle',kind='control',d=dict(d,packet=bad),answer=pin(ap),unknown=[j for j,r in enumerate(fixed) if r is None]))
    # Inputs are exported without answers. This is procedural separation only.
    records=[]
    for j in jobs:
        r=launch(j['tag'],j['d'],caps);records.append(r)
        dump('CALL_'+j['tag'],dict(utc=utc(),**r));print('DONE',j['tag'],r['status'],r['seconds'],flush=True)
    dump('SEAL_'+name,dict(utc=utc(),before_grading=True,procedural_not_OS_blinded=True,records=records))
    grades=[]
    for j,r in zip(jobs,records):
        a=read(ROOT/j['answer']['path']);p=j['d']['packet'];out=read(ROOT/r['output']['path'])
        original=dict(p,crib=a['plaintext']);assert verify(original,a['key']) if j['kind']!='null' else True
        grade=dict(tag=j['tag'],kind=j['kind'],seconds=r['seconds'],status=r['status'],certified=bool(out.get('key')))
        if r['tables']:
            z=np.load(ROOT/r['tables']['path']);grade['accuracy']=score(original,a['key'],z['S'],z['H'],j['unknown'])
            grade['anatomy']=anatomy(original,a['key'],z['H'],z['S'],j['unknown'])
        else:grade['accuracy']=dict(moved_top1=0.,B_top1=0.,reason='No table sealed within budget')
        if out.get('key'):assert replay(p,out['key'])
        grade['passes_signal']=(grade['accuracy']['B_top1']>=.9 if unknownB else grade['accuracy']['moved_top1']>=.9)
        if name=='joint':grade['passes_signal'] &= grade['accuracy']['moved_top1']>=.9
        grade['passes_rung']=bool(grade['certified'] and (grade['passes_signal'] if name!='joint' else True))
        grade['equivalent_key_rule']='Exact legal re-encryption decides key success; raw B-row agreement is diagnostic in the joint rung.'
        grades.append(grade)
    plants=[g for g in grades if g['kind']=='plant'];controls=[g for g in grades if g['kind']=='control']
    metric='B_top1' if unknownB else 'moved_top1'
    result=dict(utc=utc(),name=name,grades=grades,plant_passes=sum(g['passes_rung'] for g in plants),
        certified_plants=sum(g['certified'] for g in plants),certified_controls=sum(g['certified'] for g in grades if g['kind']!='plant'),
        control_signal_ok=all(g['accuracy'][metric]<=.1 for g in controls),
        supplied=dict(whole_text=1027,card_names=True,B=not unknownB,swaps='all' if swaps_supplied else 'letters outside fixed unknown order',unknown_swaps=k if k is not None else 26),budget=caps)
    result['passed2']=len(plants)==2 and result['plant_passes']==2 and result['control_signal_ok']
    dump('GRADE_'+name,result);clock('stage_'+name+'_complete');checkpoint(name+' sealed supplied-text rung')
    print('GRADE',name,[(g['tag'],g['accuracy']['moved_top1'],g['accuracy']['B_top1'],g['certified']) for g in grades],flush=True)
    return result


def main():
    if len(sys.argv)>1 and sys.argv[1]=='worker':return worker(sys.argv[2],sys.argv[3],float(sys.argv[4]))
    assert read(R/'CONTROLS1258.json')['all_pass']
    first=rung('k8',k=8)
    if all(g['accuracy']['moved_top1']<.9 for g in first['grades'] if g['kind']=='plant'):
        dump('STOP1258',dict(utc=utc(),stage='Stage2k8',reason='Both plants fail frozen moved-row signal; no later rungs.'));return
    rung('k16',k=16)
    a=rung('Bonly',unknownB=True,swaps_supplied=True)
    if not a['passed2']:
        dump('STOP1258',dict(utc=utc(),stage='Stage3a',reason='Swaps-supplied unknownB did not pass2/2; joint rung requires2/2.'));return
    b=rung('joint',unknownB=True)
    if not b['passed2']:
        dump('STOP1258',dict(utc=utc(),stage='Stage3b',reason='Joint unknownB/swaps did not pass2/2; cohort requires2/2.'));return
    c=rung('cohort',unknownB=True,cohort=True)
    dump('COHORT1258',dict(utc=utc(),successes=c['certified_plants'],nulls_legal=c['certified_controls'],plants=4,nulls=2))


if __name__=='__main__':main()
