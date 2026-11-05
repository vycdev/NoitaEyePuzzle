"""Frozen synthetic screen; no real Eye payload access."""
import sys;sys.dont_write_bytecode=True
from m81_1054_nulls import *
clock('stage2_start')
assert read(R/'PROPOSALS1054.json')['count']==12
write(R/'SCREEN_BUILD1054.json',dict(sources=[pin(ROOT/p) for p in ['scripts/m81_1054_model.py','scripts/m81_1054_nulls.py','scripts/m81_1054_screen.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp']],protocol=pin(R/'PROPOSALS1054.json'),eye_access=False))
rows=[]
for m,model in enumerate(MODELS):
    clock('stage2_before_model',model=model)
    cases=[]
    for i,book in enumerate([1095,430]):
        keyrng=random.Random(1054110000+100*m+i);key=[keyrng.randrange(1,83),keyrng.randrange(82),keyrng.randrange(82),keyrng.randrange(83)]
        text,source=plant(book,model,key,1054100000+100*m+i)
        cipher,collisions=encode(model,key,text,True);f=facts(cipher,collisions)
        base=f'screen_{model}_{i}';write(G/f'inputs/{base}.json',dict(ciphertext=cipher));write(G/f'answers/{base}.json',dict(plaintext=text,key=key,source=source))
        case=dict(parent=i,book=book,facts=f,mask_source_status=source['mask_source_status'],conditioning=source['conditioned'],input=pin(G/f'inputs/{base}.json'),answer=pin(G/f'answers/{base}.json'),null_status='NOT_NEEDED_HARD_FACT_FAILURE')
        if f['pass']:
            child,cert=null(cipher,1054120000+100*m+i);write(G/f'inputs/{base}_null.json',dict(ciphertext=child));write(R/f'SCREEN_NULL_{model}_{i}_1054.json',cert)
            case.update(null_status='CERTIFIED',null_input=pin(G/f'inputs/{base}_null.json'),certificate=pin(R/f'SCREEN_NULL_{model}_{i}_1054.json'))
        cases.append(case)
        print(model,i,'maskbuild',source['mask_source_status'],'fail',[k for k,v in f['checks'].items() if not v], 'copies',f['copies'],'chi',round(f['pearson'],2),flush=True)
    rows.append(dict(model=model,cases=cases,status='QUALIFIED' if all(c['facts']['pass'] for c in cases) else 'KILLED_FROZEN_SOURCE_OR_FACTS'))
    write(R/'SCREEN1054.json',dict(models=rows,eye_access=False))
    clock('stage2_model_complete',model=model,status=rows[-1]['status'])
kept=[r['model'] for r in rows if r['status']=='QUALIFIED'][:3]
write(R/'SELECTION1054.json',dict(kept=kept,screened=8,duplicates_not_tested=4,status='QUALIFIERS' if kept else 'NO_QUALIFIER',rule='All frozen facts in both fixed parents; no selected key redraw; at most3 in catalogue order; <=2^40 complete domain.'))
clock('stage2_complete',kept=kept)
checkpoint('stage2 synthetic observables and matched-null screen')
