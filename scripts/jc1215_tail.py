"""Coupled legal synthetic feature additions, never a fit to Eye symbols.

Clock alignment is a sufficient construction for isomorphic copied passages,
not a necessary condition on the entire decoded design.
"""
from jc1215_engine import *
from jc1215_prepare import fresh,features,pattern
def aligned_keys(cfg,maps):
    out=[]
    for P in cfg['periods']:
        for oo in itertools.product(*cfg['body_offsets']):
            ok=all(m['s']>=49 and m['u']>=49 and (m['s']-ALIGN[m['i']]+oo[m['i']]-m['u']+ALIGN[m['j']]-oo[m['j']])%P==0 for m in maps)
            if ok:out.append((P,list(oo)))
    return out
def main():
    clock('stage4_beatty_features');watch(True);publication()
    from jc1215_models import draw,encode,replay
    from jc1215_verify import encrypt,verify
    cfg=read(R/'CONTRAST_FREEZE1215_M1_BEATTY17.json')['config'];maps=read(R/'EYE_MAP_METADATA1215.json')['maps'];books=read(R/'RESERVATIONS1215.json')['books']
    rows=[];allmaps=[];first=None
    for index,m in enumerate(maps):
        candidates=aligned_keys(cfg,allmaps+[m])
        if not candidates:
            first=dict(feature='map_passage_'+str(index),passage=m,reason='No legal period/body-offset tuple simultaneously aligns the literal-copy construction clocks for the accumulated passages',scope='Sufficient literal-copy construction only; general ciphertext-isomorphism solutions under the full design are not ruled out');break
        allmaps.append(m)
    dump('MAP_ALIGNMENT1215',dict(utc=utc(),total_maps=18,max_aligned_prefix=len(allmaps),first_alignment_obstruction=first,full_design_impossibility=False))
    # Test the strongest constructible prefix first, then add the mask.  With
    # full alignment and one predecessor copied, each passage has one fixed
    # body-chart renaming even when predecessor memory is active.
    levels=[('MAPS',allmaps,False),('MASK',allmaps,True)]
    for level,mm,mask in levels:
        align=aligned_keys(cfg,mm)
        if not align:break
        batch=[]
        for i,book in enumerate(books):
            seed=1215020000+i;tag=f'TAIL_BEATTY1215_{level}_{i}'
            # Copy one predecessor too, to make each emitted first phase agree.
            extended=[m|dict(s=m['s']-1,u=m['u']-1,n=m['n']+1) for m in mm]
            pt,prov=fresh(book,seed,extended,mask)
            if pt is None:
                first=first or dict(feature=level,case=i,construction=prov,scope='Literal-copy source construction only')
                rows.append(dict(tag=tag,status='CONSTRUCTION_FAILED',construction=prov));continue
            k,s=draw(seed+100,cfg);P,oo=align[i%len(align)];k.update(period=P,offsets=oo,tau=[1]*27)
            ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct and encrypt(cfg,k,s,pt)==ct
            ff=features(ct,maps)
            exact=all(pattern(ct[m['i']][m['s']:m['t']])==pattern(ct[m['j']][m['u']:m['v']]) for m in mm)
            exact=exact and (not mask or ff['E1_W1_mask_matches']==49)
            if not exact:
                rows.append(dict(tag=tag,status='CONSTRUCTION_FAILED',reason='Encoded copy did not preserve the intended equality pattern',features=ff));first=first or dict(feature=level,case=i,reason='Physical map-pattern check failed');continue
            ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(config=cfg,ct=ct));write(ap,dict(config=cfg,key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov))
            batch.append(dict(tag=tag,seed=seed,key_seed=seed+100,book=book['book'],input=pin(ip),answer=pin(ap),features=ff,cap=1800,level=level,intended_maps=len(mm),mask_required=mask))
        dump('TAIL_FREEZE1215_'+level,dict(utc=utc(),packets=batch,decoder=pin(ROOT/'generated/bp1206/bp1206_solver3'),config=cfg,source=pin(Path(__file__)),before_decode=True,key_prior='Fresh naming/affine/rank key, period/offsets conditioned on sufficient map-clock alignment and tau fixed to constant1 across both coupled feature levels; legal restricted subfamily, not the original uniform key prior',owner_gate_credit=False))
        checkpoint('freeze BEATTY feature addition '+level)
        for row in batch:
            clock('stage4_before_'+row['tag']);watch();publication()
            if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<=row['cap']+RESERVE+10:
                rows.append(row|dict(status='NOT_RUN_TIME'));continue
            spec=read(ROOT/row['input']['path']);o=call(spec,row['cap'],row['tag']);r=row|dict(status=o['status'],seconds=o.get('seconds'),counters={k:o.get(k) for k in ['global_settings','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','solved_horizon']})
            if o['status']=='UNSAT':
                dump('FAILED_CONTROL1215',dict(utc=utc(),row=r,reason='UNSAT on a certified legal feature-addition puzzle'));rows.append(r);dump('TAIL1215',dict(rows=rows,first_construction_obstruction=first,FAILED_CONTROL=True));return
            if o['status']=='SAT':
                assert verify(o,cfg,spec['ct'])==1027
                answer=read(ROOT/row['answer']['path']);correct=sum(x==y for a,b in zip(o['plaintext'],answer['plaintext']) for x,y in zip(a,b))
                r.update(all_nine_reencrypted=True,depth=1027,raw_correct_characters=correct)
            rows.append(r);dump('TAIL1215',dict(utc=utc(),rows=rows,first_construction_obstruction=first,full_design_impossibility=False))
        checkpoint('BEATTY feature addition '+level+' completed calls')
        if len(mm)<18:break
    dump('TAIL1215',dict(utc=utc(),rows=rows,first_construction_obstruction=first,full_design_impossibility=False))
if __name__=='__main__':main()
