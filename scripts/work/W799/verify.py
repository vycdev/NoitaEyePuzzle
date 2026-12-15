"""Check the generator without W780's component plan and stress scan boundaries."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from random import Random
import json
import re
import time
import unicodedata
from base import L,W,ROOT,CELLS,ROLES,model,physical,practice,save
from detector import detect,joins
from main import load
from replay import other


def plain(lang,rng):
    # Rebuild the five policy by direct slices. The early prefix of each
    # row comes from the earlier panel with its longest common prefix.
    book=L.TEXT[lang][0]
    rows=[]
    retries=0
    for p,n in enumerate(L.LENS):
        spans={1:((25,4),(33,4)),8:((21,4),(28,1),(32,3),(36,2),(41,1))}.get(p,())
        for _ in range(50):
            parts=[]
            for a,w in spans:
                other=rows[0 if p==1 else 6]
                while True:
                    k=rng.randrange(len(book)-w)
                    v=book[k:k+w]
                    if v[0]!=other[a] and v[-1]!=other[a+w-1]:
                        parts.append((a,w,v))
                        break
            j=rng.randrange(len(book)-n)
            x=[None]+book[j:j+n-1]
            if p:
                s,q=max((L.SPRE[z,p],z) for z in range(p))
                if p in (1,8):
                    q,s=(0,49) if p==1 else (6,42)
                x[1:s+1]=rows[q][1:s+1]
                for a,w,v in parts:
                    x[a:a+w]=v
            if (p==1 and x[50]==rows[0][50]) or any(
                    x[L.SPRE[z,p]+1]==rows[z][L.SPRE[z,p]+1] for z in range(p)):
                retries+=1
                continue
            rows.append(x)
            break
        else:
            raise AssertionError('unexpected packet restart')
    return rows,retries


def check(cell):
    l,a=cell
    K=len(L.TEXT[l][1])
    totals={}
    for role in ROLES:
        rows=load(l,a,role)
        for i,rec in enumerate(rows):
            seed='799/main/%s/%d/%s/%d/'%(l,a,role,i)
            orig,retries=plain(l,Random(seed+'source'))
            rng=Random(seed+'place')
            p,q,r=rng.sample(range(9),3)
            while p==0:
                p,q,r=rng.sample(range(9),3)
            shifts=0
            while True:
                u=rng.randint(50,L.LENS[p]-51)
                v=rng.randint(50,L.LENS[q]-43)-8
                w=rng.randint(50,L.LENS[r]-43)
                if u!=v and v!=w and w!=u:
                    break
                shifts+=1
            assert rec['origins']==[[p,u],[q,v],[r,w]]
            if role!='absent':
                orig[q][v+8:v+51]=orig[p][u+8:u+51]
                orig[r][w:w+43]=orig[p][u:u+43]
                if role!='uninterrupted':
                    rng=Random(seed+'edit')
                    for x,j in [(p,u+10),(q,v+45),(r,w+14)]:
                        orig[x][j]=rng.choice([h for h in range(K) if h!=orig[x][j]])
            tx,org,key,count=practice(l,a,role,i)
            assert count==(retries,0,shifts) and tx==[x[1:] for x in orig]
            direct=L.W7.make_key('NC'+str(a),K,Random(seed+'key'))
            ct=physical(tx,direct)
            assert ct==model.encode(tx,key)
            result=other(ct)
            assert all(rec[k]==v for k,v in json.loads(json.dumps(result)).items())
        totals[role]=len(rows)
    print(cell,totals,flush=True)
    return l+str(a),totals


def boundaries():
    # Maximum touching c21 and the panel end. Exact 24, 3 repeats
    # and 6 literals passes. Each single threshold violation must fail.
    cases=[]
    for width,reps,lit,expected in [(24,3,6,True),(23,3,5,False),(24,2,6,False),
                                    (24,3,7,False),(28,4,7,True),(28,4,8,False)]:
        row=list(range(width-reps))+list(range(15,15+reps))
        second=[v if v<lit else v+32 for v in row]
        rows=[[0]*21+row,[0]*21+[80]+second]+[[0]*21 for _ in range(7)]
        for reverse in (False,True):
            if reverse:
                rows[0],rows[1]=rows[1],rows[0]
            hits,_,_=detect(rows,True)
            assert bool(hits)==expected
            if expected:
                assert hits==[(0,1,-1 if reverse else 1,21+reverse,21+reverse+width)]
            cases.append((width,reps,lit,reverse,expected))
    # A qualified prefix must not leak through a longer unqualified
    # maximal bijection. The new column raises 6/24 to 7/25 literal.
    x=list(range(21))+[15,16,17]
    y=[v if v<6 else v+32 for v in x]
    rows=[[0]*21+x+[81],[0]*21+[80]+y+[81]]+[[0]*21 for _ in range(7)]
    assert not detect(rows,True)[0]
    # The third edge starts at the end of one group or one before it.
    edges={(0,1):{3:[(21,45,1,0),(45,69,1,0)]},
           (0,2):{1:[(21,69,1,0)]},(1,2):{-2:[(48,72,1,0)]}}
    assert len(joins(edges))==1
    edges[1,2][-2]=[(47,72,1,0)]
    assert sorted(v[0][3] for v in joins(edges).values())==[1,24]
    return cases


if __name__=='__main__':
    begin=time.monotonic()
    for lang in ('EN','FI'):
        source=model.INPUT['kal_'+lang.lower()+'.txt'].read_text()
        text=unicodedata.normalize('NFC',source).upper()
        digits,alpha=L.TEXT[lang]
        assert ''.join(map(alpha.__getitem__,digits))==re.sub('[^'+alpha[:-1]+']+',' ',text).strip()
    cases=boundaries()
    with ProcessPoolExecutor(max_workers=2) as pool:
        result=dict(pool.map(check,CELLS))
    extras=[W/'W780'/f for f in ('local.py','closure.py','audit.py','epochs.py')]
    save('verify',dict(boundaries=cases,masked_prefix=True,touching=True,books=True,
                       cells=result,inputs={str(p.relative_to(ROOT)):model.receipt(p) for p in extras},
                       seconds=round(time.monotonic()-begin,3)))
