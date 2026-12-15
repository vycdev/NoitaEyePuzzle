"""Follow-up 1. Replay all primary peaks and test the E1 exception separately."""
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
from ctypes import CDLL,c_int,c_char_p,POINTER
from itertools import combinations,product
import json
import time
from base import (CELLS,EYE,L,ROLES,OUT,TMP,WIDTH,START,model,stream,practice,save,
                  physical,source,insert,alignment)
from detector import detect,summary,enumerate_intervals,TRIPLES
from main import load,tails

slide=CDLL(str(TMP/'slide.so')).intervals
slide.argtypes=[c_char_p,POINTER(c_int),POINTER(c_int),c_int]
slide.restype=c_int


def other(rows):
    buf=(c_int*(5*4096))()
    raw=b''.join(b'\0'+bytes(row[1:]) for row in rows)
    n=slide(raw,(c_int*9)(*map(len,rows)),buf,len(buf)//5)
    assert n>=0
    intervals=[tuple(buf[i:i+5]) for i in range(0,n*5,5)]
    assert intervals==enumerate_intervals(rows)
    groups=defaultdict(list)
    for p,q,d,i,j in intervals:
        v=groups[p,q,d]
        if v and v[-1][1]>i:
            v[-1][1]=j
            v[-1][2]+=1
        else:
            v.append([i,j,1])
    # Select pairs with a common final panel and close to the left.
    winners={}
    joins=0
    for (p,r,b),(q,s,c) in product(groups,repeat=2):
        if r!=s or p>=q:
            continue
        a=b-c
        if (p,q,a) not in groups:
            continue
        for u,v,w in product(groups[p,q,a],groups[p,r,b],groups[q,r,c]):
            # Use r as the reference clock.
            lo=max(u[0]+b,v[0]+b,w[0]+c)
            hi=min(u[1]+b,v[1]+b,w[1]+c)
            if hi<=lo:
                continue
            cost=0
            for (i,j,num),x,y,d in ((u,p,q,a),(v,p,r,b),(w,q,r,c)):
                if num==1:
                    continue
                cost+=sum((rows[x][t]==rows[x][h])!=(rows[y][t+d]==rows[y][h+d])
                          for t,h in combinations(range(i,j),2))
            key=p,q,r,a,b
            score=(*sorted([u[2],v[2],w[2]]),hi-lo,cost)
            winners[key]=max(score,winners.get(key,()))
            joins+=1
    order=sorted(sorted(winners),key=winners.get,reverse=True)
    top=winners[order[0]] if order else (0,)*5
    return dict(score=top,winner=order[0] if order else None,alignments=len(order),joins=joins,
                ties=sum(x==top for x in winners.values()),intervals=n,
                groups=sum(map(len,groups.values())),offsets=len(groups))


def alt(l,a,role,i):
    args=('c48',l,a,role,i)
    rng=stream(*args,'place')
    panels=rng.sample(range(9),3)
    while True:
        origins=[rng.randint(48 if (p==0 and n==51) else 50,L.LENS[p]-n)-s
                 for p,n,s in zip(panels,WIDTH,START)]
        if len(set(origins))==3:
            break
    org=dict(zip(panels,origins))
    tx,_,_=source(l,*args)
    K=len(L.TEXT[l][1])
    insert(tx,org,K,stream(*args,'edit'),role)
    key=L.W7.make_key('NC'+str(a),K,stream(*args,'key'))
    ct=model.encode(tx,key)
    verify=i<20
    h,g,j=detect(ct,verify)
    if verify:
        assert physical(tx,key)==ct and other(ct)['score']==summary(j,alignment(org))['score']
    return json.loads(json.dumps(summary(j,alignment(org)))),panels[0]==0


def run(cell):
    label=cell[0]+str(cell[1])
    main=json.loads((OUT/'main.json').read_text())
    target=main['observed']['score']
    prev=main['cells'][label]
    replayed=Counter()
    data={}
    e1=Counter()
    refs=[]
    for role in ROLES:
        rows=load(*cell,role)
        data[role]=[]
        for i,w in enumerate(rows):
            tx,org,key,count=practice(*cell,role,i)
            v=other(model.encode(tx,key))
            assert all(w[k]==val for k,val in json.loads(json.dumps(v)).items())
            if role=='ref':
                refs.append(w['score'])
            else:
                small=min(sum(u<=w['score'] for u in refs),sum(u>=w['score'] for u in refs))
                replayed[role]+=small<=9
            val,e=alt(*cell,role,i)
            data[role].append(val)
            e1[role]+=e
    assert all(prev['arms'][r]['rejected']==replayed[r] for r in ROLES[1:])
    assert prev['eye']==tails(sorted(refs),target)
    scores=sorted(v['score'] for v in data['ref'])
    arms={r:recsets(vals,scores,target,r) for r,vals in data.items()}
    bound={k:[8*n/(9*1999),8*n/(9*1999)+1/9] for k,n in prev['eye'].items() if k!='p'}
    result=dict(replayed=sum(len(v) for v in data.values()),bounds=bound,e1=e1,
                tails=tails(scores,target),arms=arms)
    print(label,result,flush=True)
    return label,result


def recsets(vals,scores,target,r):
    return dict(n=len(vals),empty=sum(w['winner'] is None for w in vals),
                rejected=sum(tails(scores,w['score'])['p']<=.01 for w in vals),
                selected=sum(w['selected'] for w in vals) if r!='absent' else None)


def count_menu():
    # Place the earliest aligned 24-window in three panels. Its minimum
    # raw start is 21, uniquely, and all three starts must differ.
    count=0
    for triple in TRIPLES:
        for first in triple:
            m,n=[L.LENS[p]-45 for p in triple if p!=first]  # possible starts 22..len-24
            count+=m*n-min(m,n)
    return count


if __name__=='__main__':
    begin=time.monotonic()
    with ProcessPoolExecutor(max_workers=2) as pool:
        result=dict(pool.map(run,CELLS))
    j=json.loads((OUT/'main.json').read_text())
    assert count_menu()==j['menu']['possible_triples']
    eye=other(L.EYES)
    assert list(eye['score'])==j['observed']['score'] and eye['winner']==EYE
    save('replay',dict(cells=result,menu=count_menu(),eye=eye,seconds=round(time.monotonic()-begin,3)))
