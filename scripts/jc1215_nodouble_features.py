"""Frozen fixed-key construction, then exact frozen puzzle decoder contrasts."""
from jc1215_engine import *
from jc1215_prepare import fresh,features,pattern
def main(count=18,mask=False):
    clock('stage4_feature_construction');watch(True);publication()
    from jc1215_models import draw,encode,replay
    from jc1215_verify import encrypt,verify
    cfg=read(R/'CONTRAST_FREEZE1215_M1_BEATTY17.json')['config'];maps=read(R/'EYE_MAP_METADATA1215.json')['maps'][:count];books=read(R/'RESERVATIONS1215.json')['books']
    label=f'MAP{count}'+('_MASK' if mask else '')+'_NODOUBLE';plan=R/f'FEATURE_PLAN1215_{label}.json'
    if not plan.exists():
        dump('FEATURE_PLAN1215_'+label,dict(utc=utc(),label=label,maps=maps,mask=mask,seeds=[1215030000+i for i in range(4)],key_seeds=[1215030100+i for i in range(4)],construction_cap=60,decoder_cap=1800,tau_fixed=1,no_doubles=True,construction='Free only map/mask cells and opening-equivalent cells; retain fresh prose elsewhere. Cipher equality patterns, >=3repeats, <=25% literal matches; fixed fresh key. No ciphertext values taken from Eye.',UNSAT_scope='Fixed key/retained source only; not design impossibility',source=pin(ROOT/'scripts/jc1215_nodouble_cp.py'),owner_rule='Legal physical witnesses only proceed to decoder. Completed decoderUNSAT=FAILED_CONTROL; capped resultsUNKNOWN; no gate credit'))
        checkpoint('freeze '+label+' fresh-key construction rule before generation')
    rows=[];batch=[]
    for i,book in enumerate(books):
        seed=1215030000+i;tag=f'FEATURE1215_{label}_{i}';ip=G/f'inputs/{tag}_construct.json';op=G/f'answers/{tag}.json'
        if not op.exists():
            pt,prov=fresh(book,seed);assert pt is not None;k,s=draw(seed+100,cfg);k['tau']=[1]*27
            write(ip,dict(config=cfg,key=k,sigma=s,plaintext=pt,maps=maps,mask=mask,seed=seed,cap=60,provenance=prov,no_doubles=True))
            m=run([PY,'-B','scripts/jc1215_nodouble_cp.py',str(ip),str(op)],75,tag+'_construct')
            if m['reason']!='EXIT':rows.append(dict(tag=tag,construction='CAPPED',resource=pin(R/f'RESOURCE_{tag}_construct.json')));continue
        a=read(op);r=dict(tag=tag,construction=a['status'],construction_seconds=a['seconds'],construction_branches=a['branches'],construction_conflicts=a['conflicts'],source_scope=a['key_scope'],maps_required=count,mask_required=mask)
        if a['status'] not in ['OPTIMAL','FEASIBLE']:
            r['UNSAT_is_not_design_impossibility']=True;rows.append(r);continue
        ct=a['ciphertext'];assert encrypt(cfg,a['key'],a['sigma'],a['plaintext'])==ct
        ff=features(ct,read(R/'EYE_MAP_METADATA1215.json')['maps'])
        rich=[]
        for q in maps:
            x=ct[q['i']][q['s']:q['t']];y=ct[q['j']][q['u']:q['v']];rich.append(pattern(x)==pattern(y) and len(x)-len(set(x))>=3 and 4*sum(u==v for u,v in zip(x,y))<=len(x))
        assert all(rich) and (not mask or ff['E1_W1_mask_matches']==49) and ff['ciphertext_adjacent_doubles']==0
        dp=G/f'inputs/{tag}.json';write(dp,dict(config=cfg,ct=ct));r.update(input=pin(dp),answer=pin(op),features=ff,rich_map_checks=rich,physical_reencryption_cells=1027,source_letters_retained=a['source_letters_retained'],cap=1800);batch.append(r)
    dump('FEATURE_FREEZE1215_'+label,dict(utc=utc(),construction_failures=rows,packets=batch,before_decoder=True,decoder=pin(ROOT/'generated/bp1206/bp1206_solver3'),owner_gate_credit=False))
    checkpoint('seal '+label+' design-legal feature witnesses before decoding')
    for r in batch:
        tag=r['tag'];clock('before_feature_'+tag);watch();publication()
        state=read(job_path()/'PROGRESS.json')
        if 'eye_M1_STERN17' in state['completed'] and not (R/'EYE_CONTRAST1215_M1_STERN17.json').exists():
            r['status']='PENDING_STERN_PRIORITY';rows.append(r);dump('FEATURE1215_'+label,dict(utc=utc(),rows=rows,pending_stern_priority=True));checkpoint('defer next BEATTY feature call for STERN17 priority');return
        if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<1800+RESERVE+10:r.update(status='NOT_RUN_TIME');rows.append(r);continue
        spec=read(ROOT/r['input']['path']);o=call(spec,1800,tag);r.update(status=o['status'],seconds=o.get('seconds'),counters={k:o.get(k) for k in ['global_settings','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','solved_horizon']})
        if o['status']=='UNSAT':
            dump('FAILED_CONTROL1215',dict(utc=utc(),row=r,reason='Completed UNSAT contradicts certified legal feature packet'));rows.append(r);dump('FEATURE1215_'+label,dict(rows=rows,FAILED_CONTROL=True));checkpoint('FAILED_CONTROL on '+label);return
        if o['status']=='SAT':
            assert verify(o,cfg,spec['ct'])==1027;r.update(depth=1027,all_nine_reencrypted=True)
        rows.append(r);dump('FEATURE1215_'+label,dict(utc=utc(),rows=rows,owner_gate_credit=False))
    dump('FEATURE1215_'+label,dict(utc=utc(),rows=rows,owner_gate_credit=False));checkpoint(label+' construction and decoder verdicts')
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 18,'--mask' in sys.argv)
