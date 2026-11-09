"""Fresh synthetic open-tail comparisons; never read an Eye payload."""
from tk1234_controls import *
def partial_probe(rung,version,cap=120,**options):
    assert (R/'STAGE2_1234.json').exists(),'Wait until the automatic frozen ladder has ended; do not cross its worker waves.'
    clock('open_partial_'+rung,True);p,a=plant(('EN','FI')[version%2],1234006000000+100*version);p.update(options)
    if p.pop('transport',False):p=transport(p)
    p.update(engine=p.get('engine','localanneal'),crib=crib(a['plaintext'],rung))
    if p.get('q_prior',False):
        counts=[[0]*83 for _ in range(83)]
        for cr,pr in zip(p['ciphertext'],p['crib']):
            for t,(y,x) in enumerate(zip(cr,pr)):
                if x is not None:counts[y][(3*x+t)%83]+=1
        p['q_order']=[sorted(range(83),key=lambda v:(-count[v],v)) for count in counts]
    tag=f'open_v{version}_{rung}';write(G/f'answers/{tag}.json',a)
    out,row=call(tag,p,cap);return out,row
def prefix_controls():
    assert (R/'STAGE2_1234.json').exists(),'No extra numerical helper alongside the frozen ladder.'
    clock('prefix_supplied_key_controls',True);rows=[]
    for li,lang in enumerate(('EN','FI')):
        for ri,rung in enumerate(('100','50','25','opening24','opening12','nothing')):
            p,a=plant(lang,1234006009000+li*100+ri);p.update(engine='localanneal',fixed_key=dict(T=a['T'],q=a['q']),crib=crib(a['plaintext'],rung));out,row=call(f'local_prefix_control_{lang}_{rung}',p,10);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];rows.append(row)
    dump('LOCAL_PREFIX_CONTROLS1234',dict(utc=utc(),status='PASS',rows=rows,characters=12324,scope='12supplied-complete-key controls; this is not unknown-key or gate credit. Released letters are inferred from the key, never supplied.'))
def panel(rung,version,engine='localanneal',cap=600,**options):
    assert (R/'STAGE2_1234.json').exists()
    clock('open_four_plant_panel_'+str(version),True);rows=[];outputs=[]
    dump(f'OPEN_PLAN_{version}_1234',dict(utc=utc(),rung=rung,engine=engine,cap=cap,options=options,languages=['EN','EN','FI','FI'],seed_base=1234006000000+1000*version,workers=2,releases=V,rule='At least3/4>=98%correct and every residual difference certified by legal exact all-body re-encryption; four outputs sealed before answer evaluation. No gate or Eye admission from100/50/25alone.'))
    for offset in (0,2):
        tasks=[]
        for i in range(offset,offset+2):
            tag=f'open_panel{version}_{rung}_{i}';left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
            if left<cap+1230:
                outputs.append((dict(status='NOT_RUN_TIME_LIMIT',keys=[]),dict(tag=tag,status='NOT_RUN_TIME_LIMIT',seconds=0,cap_seconds=cap,remaining=left)));continue
            p,a=plant(('EN','EN','FI','FI')[i],1234006000000+1000*version+i);p.update(options);p.update(engine=engine,crib=crib(a['plaintext'],rung))
            if p.pop('transport',False):p=transport(p)
            if p.get('q_prior',False):
                counts=[[0]*83 for _ in range(83)]
                for cr,pr in zip(p['ciphertext'],p['crib']):
                    for t,(y,x) in enumerate(zip(cr,pr)):
                        if x is not None:counts[y][(3*x+t)%83]+=1
                p['q_order']=[sorted(range(83),key=lambda v:(-count[v],v)) for count in counts]
            write(G/f'answers/{tag}.json',a);tasks.append((tag,p,cap))
        outputs.extend(wave(tasks))
    # Pair completion order is deterministic from wave(); time-deferral rows
    # retain explicit tags and are never counted as completed cases.
    dump(f'OPEN_SEAL_{version}_1234',dict(utc=utc(),rows=[r for o,r in outputs],before_answer_evaluation=True))
    for out,row in outputs:
        correct=None;equivalent=False;diff=None
        if out['keys']:
            answer=read(G/f'answers/{row["tag"]}.json');key=out['keys'][0];correct=sum(x==y for r,s in zip(key['plaintext'],answer['plaintext']) for x,y in zip(r,s));diff=[[b,t] for b,(r,s) in enumerate(zip(key['plaintext'],answer['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y];packet=read(ROOT/row['input']['path']);verify(packet,key);assert physical(answer['plaintext'],answer['T'],answer['q'])==packet['ciphertext'];equivalent=True
        rows.append(row|dict(correct=correct,differences=diff,legal_ciphertext_equivalence_certified=equivalent,success=correct is not None and correct>=1007 and equivalent))
    result=dict(utc=utc(),version=version,rung=rung,engine=engine,cap=cap,rows=rows,solved=sum(r['success'] for r in rows),passed=sum(r['success'] for r in rows)>=3);dump(f'OPEN_PANEL_{version}_1234',result);print('OPEN PANEL',version,rung,'solved',result['solved'],'of4',flush=True);return result
if __name__=='__main__':
    if sys.argv[1]=='probe':partial_probe(sys.argv[2],int(sys.argv[3]),float(sys.argv[4]) if len(sys.argv)>4 else 120)
    else:globals()[sys.argv[1]]()
