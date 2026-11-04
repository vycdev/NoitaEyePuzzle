from rt1023_common import *
from rt1023_run import *
from rt1023_sources import *
from rt1023_nulls import null
import random
checkpoint('stage2_fresh_before_generation')
assert read(OUT/'FRESH_FREEZE1023.json')['status']=='FROZEN_BEFORE_GENERATION'
assert read(OUT/'FRESH_BUILD_SUPPLEMENT1023.json')['new_binary']['sha256']==sha(GEN/'engine')
books=read(OUT/'RESERVATIONS1023.json')['new_books'];packets=[]
for i,book in enumerate(books):
    a=book['A'];text,source=plant_text(book['book'],a,1023200000+i)
    rng=random.Random(1023300000+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
    ct=physical(83,a,w,q,text=text)[1];cr=[b[:n] for b,n in zip(text,SHAPE)]
    base={'n':83,'a':a,'ct':ct,'cr':cr}
    write(GEN/f'inputs/fresh_{i}_plant.json',base)
    write(GEN/f'answers/fresh_{i}.json',{'w':w,'q':q,'text':text,'source':source})
    # Independent natural wrong opening from a separate source stream, same book and source law.
    wt,ws=plant_text(book['book'],a,1023400000+i)
    wrong={**base,'cr':[b[:n] for b,n in zip(wt,SHAPE)]};assert wrong['cr']!=cr
    child,cert=null(ct,1023500000+i)
    write(GEN/f'inputs/fresh_{i}_wrong.json',wrong);write(GEN/f'inputs/fresh_{i}_null.json',{**base,'ct':child})
    write(GEN/f'fresh_{i}_null_cert.json',cert)
    packets.extend([{'plant':i,'A':a,'kind':kind,'path':str(GEN/f'inputs/fresh_{i}_{kind}.json')} for kind in ['plant','wrong','null']])
write(OUT/'FRESH_INPUT_SEAL1023.json',{'packets':[pin(r['path']) for r in packets],'answers':[pin(GEN/f'answers/fresh_{i}.json') for i in range(4)],'separation':'procedural in one executor; no OS or human blinding claimed'})
records=[]
for r in packets:
    checkpoint('before_fresh_call',plant=r['plant'],kind=r['kind'])
    rows,rec=run(f"fresh_{r['plant']}_{r['kind']}",read(r['path']))
    records.append({**r,'call':rec,'witness':next((z for z in rows if z['type']=='witness'),None)})
    write(GEN/'fresh_progress.json',records)
write(OUT/'FRESH_OUTPUT_SEAL1023.json',{'outputs':[r['call']['output'] for r in records]})
for r in records:
    if r['kind']=='plant':
        if r['witness']:
            w=r['witness'];r['grade']=grade(83,r['A'],read(r['path'])['ct'],w['keyword'],w['q'],read(GEN/f"answers/fresh_{r['plant']}.json"))
        else:r['grade']={'owner_pass':False,'correct':0,'total':1027,'unresolved':True}
    else:r['negative_key']=r['witness'] is not None
    del r['witness']
passes=sum(r.get('grade',{}).get('owner_pass',False) for r in records);negative_keys=sum(r.get('negative_key',False) for r in records)
old=read(OUT/'EXPOSED1023.json');exposed=old['recoveries']
false_refutations=sum(r['call']['status']=='COMPLETE' and not r['call']['keys'] for r in old['records'])
verdict='DISAGREES' if negative_keys or false_refutations else ('AGREES' if exposed>=7 and passes>=3 else 'PARTIAL')
write(OUT/'FRESH1023.json',{'records':records,'passes':passes,'negative_keys':negative_keys,'negative_empty':sum(r['kind']!='plant' and r['call']['status']=='COMPLETE' for r in records),'negative_unresolved':sum(r['kind']!='plant' and r['call']['status']=='UNRESOLVED' for r in records),'stage_verdict':verdict})
checkpoint('stage2_complete',exposed=exposed,fresh=passes,negative_keys=negative_keys,verdict=verdict)
