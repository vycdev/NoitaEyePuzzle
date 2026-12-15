"""Follow-up 3. Shared 28 letters with different amounts of surrounding text."""
import json
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import time
from base import (CELLS,L,OUT,model,stream,source,insert,placement,
                  physical,alignment,save)
from detector import detect,summary
from placement import shapes,independent
from replay import other

ARMS=('short','longB','longC','clean','edited')
N=9999


def make(lang,act,i,section):
    args=(section,lang,act,i)
    K=len(L.TEXT[lang][1])
    tx,*_=source(lang,*args)
    org,_=placement(stream(*args,'place'))
    rng=stream(*args,'fourth')
    p=rng.choice([p for p in range(9) if p not in org])
    while True:
        t=rng.randint(50,L.LENS[p]-28)-15
        if t not in org.values():
            break
    key=model.nc_key(K,stream(*args,'key'),act/100)
    return tx,org,p,t,key


def variant(tx,org,p,t,arm,lang,act,i,section):
    a,b,c=org
    texts=[r[:] for r in tx]
    if arm in ('clean','edited'):
        insert(texts,org,len(L.TEXT[lang][1]),stream(section,lang,act,i,'edit'),
               'uninterrupted' if arm=='clean' else 'interrupted')
    for q,start in ((b,org[b]),(c,org[c]),(p,t)):
        if q!=p and arm in ('clean','edited'):
            continue
        lo,hi=(8,51) if q==b and arm=='longB' else (0,43) if q==c and arm=='longC' else (15,43)
        texts[q][start+lo-1:start+hi-1]=tx[a][org[a]+lo-1:org[a]+hi-1]
    return texts


def validate(tx,texts,org,p,t,arm):
    a,b,c=org
    assert len(set([p,*org]))==len(set([t,*org.values()]))==4
    for q in range(9):
        for h,x in enumerate(texts[q],1):
            j=h-(t if q==p else org.get(q,0))
            changed=(q==a and j==10) or (q==b and j==45) or (q==c and j==14)
            if arm=='edited' and changed:
                assert x!=tx[a][org[a]+j-1]
            elif ((q in (b,c,p) and 15<=j<=42)
                  or (arm in ('clean','edited','longB') and q==b and 8<=j<=50)
                  or (arm in ('clean','edited','longC') and q==c and 0<=j<=42)):
                assert x==tx[a][org[a]+j-1]
            else:
                assert x==tx[q][h-1]


def run(cell):
    lang,act=cell
    start=time.monotonic()
    target=tuple(json.loads((OUT/'main.json').read_text())['observed']['score'])
    stats={arm:Counter() for arm in ARMS}
    section='short'
    for i in range(N):
        tx,org,p,t,key=make(lang,act,i,section)
        for arm in ARMS:
            texts=variant(tx,org,p,t,arm,lang,act,i,section)
            ct=model.encode(texts,key)
            h,g,j=detect(ct)
            s=summary(j,alignment(org))
            (clean,edited),n=shapes(ct)
            if arm in ('clean','edited'):
                assert tuple(org.items()) in (clean if arm=='clean' else edited)
            if i<20:
                validate(tx,texts,org,p,t,arm)
                assert physical(texts,key)==ct
                assert other(ct)['score']==s['score']
                assert independent(ct,0)==clean and independent(ct,1)==edited
            v=stats[arm]
            ge=s['score']>=target
            edited_only=bool(edited) and not clean
            v.update(dict(n=1,selected=s['selected'],ge=ge,any=bool(j),four=s['alignments']>=4,
                          clean=bool(clean),edited=bool(edited),edited_only=edited_only,
                          one_edited_only=edited_only and len(edited)==1,
                          both=ge and edited_only,at_least_four_and_both=s['alignments']>=4 and ge and edited_only,
                          exact_truth=tuple(org.items()) in edited))
        if (i+1)%2000==0:
            print(cell,i+1,round(time.monotonic()-start,1),flush=True)
    for v in stats.values():
        v['p_upper']=(v['ge']+1)/(N+1)
    print(cell,stats,flush=True)
    return lang+str(act),dict(seconds=round(time.monotonic()-start,3),arms=stats)


if __name__=='__main__':
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=2) as pool:
        out=dict(pool.map(run,CELLS))
    save('short',dict(cells=out,seconds=round(time.monotonic()-start,3)))
