"""Stage controller for the step1284 synthetic hybrid experiment."""
from th1284_common import *
def prepared():
    clock('stage0_prepare_inputs')
    h=modules()
    import numpy as np
    from th1284_solver import proposals
    cases=read(R/'INPUTS.json')['cases'];ranks=[]
    # Rank and seal every proposal before locally regenerating the truth.
    for c in cases:
        Q=np.load(ROOT/c['tables']['soft_names.npy']['path']);rows=proposals(Q)
        rp=G/'inputs'/(c['tag']+'.rank.json');write(rp,rows);ranks.append(dict(tag=c['tag'],ranking=pin(rp)))
    dump('RANK_SEAL',dict(utc=utc(),before_truth_regeneration=True,rows=ranks))
    ev=[]
    for c in cases:
        p=read(ROOT/c['input']['path']);regen,a=h.plant(c['language'],c['seed'],26,600,'T',c['role'])
        assert dict(p,cap=600)==regen,'PILOT_REGENERATION_MISMATCH'
        ap=G/'evaluation'/(c['tag']+'.json');write(ap,a)
        ids=early(p)[:62];oracle=dict(p,cap=600,fixed_names={str(g):a['q'][g] for g in ids})
        write(G/'inputs'/('oracle_'+c['language']+'.json'),oracle)
        ev.append(dict(tag=c['tag'],language=c['language'],answer=pin(ap),early62=ids,oracle=pin(G/'inputs'/('oracle_'+c['language']+'.json'))))
    dump('EVALUATION_INPUTS',dict(rows=ev,regenerated_from_public_sources_and_seeds=True,retained_answer_files_read=False))
    checkpoint('PREPARED',rankings_sealed_before_truth=True)

def stage0(which):
    clock('stage0_'+which)
    if which=='roundtrips':
        tag='roundtrips_retry' if (G/'outputs/roundtrips.log').exists() else 'roundtrips'
        o,row=launch(tag,dict(cap=120),'roundtrips');assert o['status']=='PASS';dump('ROUNDTRIPS',dict(result=o,call=row));return
    language=which.split('_')[-1];c=next(c for c in read(R/'INPUTS.json')['cases'] if c['language']==language)
    e=next(c for c in read(R/'EVALUATION_INPUTS.json')['rows'] if c['language']==language)
    if which.startswith('oracle'):
        o,row=launch(which,read(ROOT/e['oracle']['path']),'oracle')
        ok=bool(o['keys']);dump(which.upper(),dict(passed=ok,call=row,status=o['status'],reason=o.get('reason')))
        if ok:
            h=modules();p=read(ROOT/c['input']['path']);a=read(ROOT/e['answer']['path']);h.model.verify(p,o['keys'][0]);assert o['keys'][0]['plaintext']==a['plaintext']
        checkpoint(which.upper(),passed=ok);return
    assert which.startswith('wrong')
    assert all(read(R/('ORACLE_'+l+'.json'))['passed'] for l in ('EN','FI'))
    p=read(ROOT/c['input']['path']);a=read(ROOT/e['answer']['path']);ids=e['early62'];bad={g:a['q'][g] for g in ids}
    wrong=ids[:4]
    for g,v in ((wrong[0],wrong[1]),(wrong[2],wrong[3])):bad[g],bad[v]=bad[v],bad[g]
    oracle=G/'outputs'/('oracle_'+language+'.json')
    pp=dict(p,cap=600,soft_P=str(oracle)+'.soft_marginals.npy',soft_Q=str(oracle)+'.soft_names.npy',
            name_proposals=[dict(glyph=g,value=bad[g],confidence=1.,probability=1.) for g in ids],ladder=[62],rung_seconds=585)
    o,row=launch(which,pp,'hybrid');allcores=[core for r in o.get('rungs',[]) for core in r['cores']]
    releases=[z for r in o.get('rungs',[]) for event in r['released'] for z in event['rows'] if z['kind']=='soft_name']
    wronghits=sorted({z['glyph'] for core in allcores for z in core['rows'] if z['kind']=='soft_name' and z['glyph'] in wrong})
    h=modules()
    for k in o['keys']:h.model.verify(p,k);assert k['plaintext']==a['plaintext']
    ok=bool(o['keys']) and set(wronghits)==set(wrong) and len(allcores)>0
    dump(which.upper(),dict(passed=ok,call=row,status=o['status'],wrong_glyphs=wrong,wrong_glyphs_in_certified_cores=wronghits,
          released_names=len(releases),released_wrong=sum(z['glyph'] in wrong for z in releases),released_true=sum(z['glyph'] not in wrong for z in releases),cores=len(allcores),exact_recovery=bool(o['keys'])))
    checkpoint(which.upper(),passed=ok)

def stage0_finish():
    names=['ORACLE_EN','ORACLE_FI','WRONG_EN','WRONG_FI']
    rows={name:read(R/(name+'.json')) for name in names if (R/(name+'.json')).exists()}
    passed=read(R/'ROUNDTRIPS.json')['result']['status']=='PASS' and len(rows)==4 and all(v['passed'] for v in rows.values())
    dump('STAGE0',dict(status='PASS' if passed else 'FAIL',checks=rows,roundtrips=5))
    checkpoint('STAGE0',status='PASS' if passed else 'FAIL')

def calibration():
    clock('stage1_calibration');assert read(R/'STAGE0.json')['status']=='PASS'
    import numpy as np
    rows=[]
    for c,e in zip(read(R/'INPUTS.json')['cases'],read(R/'EVALUATION_INPUTS.json')['rows']):
        assert c['tag']==e['tag'];a=read(ROOT/e['answer']['path']);rank=read(G/'inputs'/(c['tag']+'.rank.json'));earlyset=set(e['early62'])
        vals=[]
        for m in (20,40,62,83):
            chosen=rank[:m];correct=[z['glyph'] for z in chosen if z['value']==a['q'][z['glyph']]]
            vals.append(dict(m=m,correct=len(correct),precision=len(correct)/m,early62_positions_selected=len(earlyset&{z['glyph'] for z in chosen}),true_early62_covered=len(earlyset&set(correct))))
        raw=np.load(ROOT/c['tables']['soft_names.npy']['path']).argmax(axis=1)
        rows.append(dict(language=c['language'],values=vals,raw_row_argmax_correct=int((raw==np.asarray(a['q'])).sum())))
    dump('CALIBRATION',dict(utc=utc(),rows=rows,scope='Already-graded dev measurement; no standalone signal or recovery-gate credit.'))
    checkpoint('STAGE1');print(json.dumps(rows),flush=True)

def dev(language):
    clock('stage2_dev_'+language);assert read(R/'STAGE0.json')['status']=='PASS';assert (R/'CALIBRATION.json').exists()
    c=next(c for c in read(R/'INPUTS.json')['cases'] if c['language']==language);p=read(ROOT/c['input']['path'])
    pp=dict(p,cap=1500,soft_P=str(ROOT/c['tables']['soft_marginals.npy']['path']),soft_Q=str(ROOT/c['tables']['soft_names.npy']['path']),
            name_proposals=read(G/'inputs'/(c['tag']+'.rank.json')))
    o,row=launch('dev_'+language,pp,'hybrid');dump('DEV_'+language,dict(call=row,status=o['status'],certified=bool(o['keys'])))
    checkpoint('DEV_'+language,certified=bool(o['keys']))

def null_prepare(language):
    clock('stage2_null_'+language);assert read(R/'STAGE0.json')['status']=='PASS'
    c=next(c for c in read(R/'INPUTS.json')['cases'] if c['language']==language);p=read(ROOT/c['input']['path']);rng=random.Random(1284000070000+(language=='FI'))
    ct=[]
    for orig in p['ciphertext']:
        row=orig[:]
        # Fixed finite swapping preserves row histograms and avoids the exact
        # solver's immediate adjacent-equality precheck.
        for _ in range(10000):
            i,j=rng.sample(range(len(row)),2)
            row[i],row[j]=row[j],row[i]
            if any(x==y for x,y in zip(row,row[1:])):row[i],row[j]=row[j],row[i]
        assert collections.Counter(row)==collections.Counter(orig) and row!=orig;ct.append(row)
    pp=dict(p,ciphertext=ct,copies=[],cap=1800)
    o,row=launch('nullsoft_'+language,pp,'soft')
    sp=G/'outputs'/('nullsoft_'+language+'.json')
    npacket=dict(pp,cap=1500,soft_P=str(sp)+'.P.npy',soft_Q=str(sp)+'.Q.npy',name_proposals=o['proposals'])
    write(G/'inputs'/('nullhybrid_'+language+'.json'),npacket)
    dump('NULLSOFT_'+language,dict(call=row,seed=1284000070000+(language=='FI'),ciphertext_shuffled=True,histograms_preserved=True,no_doubles=True,copies_cleared=True))
    checkpoint('NULLSOFT_'+language)

def null_run(language):
    clock('stage2_null_hybrid_'+language)
    o,row=launch('null_'+language,read(G/'inputs'/('nullhybrid_'+language+'.json')),'hybrid')
    dump('NULL_'+language,dict(call=row,status=o['status'],certified=bool(o['keys'])))
    checkpoint('NULL_'+language)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare':prepared()
    elif mode=='stage0':stage0(sys.argv[2])
    elif mode=='stage0_finish':stage0_finish()
    elif mode=='calibration':calibration()
    elif mode=='dev':dev(sys.argv[2])
    elif mode=='nullsoft':null_prepare(sys.argv[2])
    elif mode=='null':null_run(sys.argv[2])
    else:raise ValueError(mode)
