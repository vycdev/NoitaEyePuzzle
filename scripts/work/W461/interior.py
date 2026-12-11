"""One marked source error per alternative, compared to the same unedited tie."""
import json, sys, time
from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod
from random import Random
import source as s
import audit, diagnose, replay
from run import write, classify
from replicate import pop

MENU=('edge_letter','edge_space','center_letter','center_space')
FIELDS='raw_presence margin_presence direct_loss composed_loss final_presence'.split()

def choose_points(seq,w,r):
    i,x,j,y,n=w
    edge=[4,5,6] if (r//2)%2==0 else [n-5,n-6,n-7]
    h=(n-1)//2
    points=[]
    for group in (edge,[h,h-1,h+1,h-2,h+2]):
        valid=[z for z in group if seq[i][x+z]!=26]
        if not valid: return None
        z=valid[0]
        points.append((i,x+z,j,y+z))
    return points

def prepare(index,books):
    master=47000001+index
    w=s.FULL[index//36]
    book=books[index%2]
    all_edges=s.ties(s.FULL)
    for source_attempt in range(10000):
        seed=master+10000000*source_attempt
        base,offs=s.tree_source(book,s.derive(seed,'source'),'P')
        text=s.project(base,s.FULL)
        assert s.graph_copy(base,s.FULL)==text
        points=choose_points(text,w,index%36)
        if points: break
    else: raise RuntimeError(master)
    variants=[text]
    degree=[]
    for i,x,j,y in points:
        letter=text[i][x]
        assert letter==text[j][y]!=26
        rng=Random(f'W461/edit/{master}/{x-w[1]}')
        a=rng.randrange(25)
        incident={e for e in all_edges if e[:2]==(i,x) or e[2:]==(i,x)}
        degree.append(len(incident))
        for repl in (a+(a>=letter),26):
            q=[line[:] for line in text]
            q[i][x]=repl
            assert all_edges-classify(all_edges,q)==incident
            variants.append(q)
    for key_attempt in range(10000):
        k=s.key(master+10000000*key_attempt)
        if not s.legal(s.encode(*k,base)): continue
        codes=[]
        for seq in variants:
            c=s.encode(*k,seq)
            if not s.legal(c): break
            codes.append(c)
        if len(codes)==5: break
    else: raise RuntimeError(master)
    for seq,c in zip(variants,codes):
        assert s.decrypt(c,k[1],k[2],k[0])==seq
    for (i,x,j,y),c in zip(points,codes[1::2]):
        assert [(a,t) for a,row in enumerate(c) for t,v in enumerate(row) if v!=codes[0][a][t]]==[(i,x)]
    return [master,source_attempt,key_attempt,[e[1]-w[1] for e in points],degree],points,codes

def chance(margin,final,e):
    i,x,j,y=e
    items=[(w,f) for w,f in zip(margin,final)
           if (w[0],w[2],w[3]-w[1])==(i,j,y-x)]
    assert items
    required=len(s.ties([f for w,f in items]))
    numerator=denominator=0
    intervals=[list(range(w[1],w[1]+w[-1]-f[-1]+1)) for w,f in items]
    masks={0:1}
    for (w,f),starts in sorted(zip(items,intervals),key=lambda p:len(p[1])):
        out=Counter()
        for start in starts:
            mask=((1<<f[-1])-1)<<start
            for key,weight in masks.items():
                if pop(mask|key)<=required:
                    out[mask|key]+=weight
                    if len(out)>200000: return None
        masks=out
    for key,v in masks.items():
        if pop(key)==required:
            denominator+=v
            if not (key>>x)&1:
                numerator+=v
    assert denominator
    if prod(map(len,intervals))<=2000:
        ref=Counter()
        for starts in product(*intervals):
            group=set().union(*(set(range(h,h+f[-1])) for h,(_,f) in zip(starts,items)))
            if len(group)==required: ref[x not in group]+=1
        assert numerator==ref[True] and denominator==sum(ref.values())
    return [numerator,denominator]

def alignment(w):
    return w[0],w[2],w[3]-w[1]

def trace(c,points,detector,dist):
    raw=list(map(list,detector(c)))
    assert raw==dist(c)
    margin=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in raw]
    p=dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83)
    w=middle=margin
    verified=0
    marked=set(map(alignment,points))
    while True:
        try: trial,step=s.choose_trim(p,w)
        except ValueError as exc:
            if 'No further endpoint' not in str(exc): raise
            return [-1,verified,[]]
        if not step: break
        if 'conflict' in step:
            involved=step['conflict']['alignment'] in marked
            middle=trial
        else:
            involved=any(alignment(w[h-1]) in marked for h in diagnose.referenced(step['proof']))
        if involved:
            replay.adjudicate(w,c,s.PAIRS,step,trial)
            verified+=1
        w=trial
    stages=[s.ties(x) for x in (raw,margin,middle,w)]
    assert stages[0]>=stages[1]>=stages[2]>=stages[3]
    outcomes=[]
    for e in points:
        # 0 absent, 1 margin cut, 2 direct cut, 3 composed cut, 4 final.
        where=sum(e in z for z in stages)
        law=chance(margin,w,e) if where>=2 else []
        if law: assert law[0]>0 if where<4 else law[0]<law[1]
        outcomes.append([where,law])
    return [len(raw),verified,outcomes]

def shard(which):
    start=time.monotonic()
    books=[s.corpus(x) for x in ('EN','FI')]
    detector=s.Detector(s.WORK)
    dist=audit.distance_detector()
    s.law_free=diagnose.fast_audit
    data=[]
    def save():
        write(f'edit{which}.json',dict(seconds=time.monotonic()-start,menu=MENU,rows=data))
    for index in range(which*324,(which+1)*324):
        if time.monotonic()-start>=1500: break
        meta,points,codes=prepare(index,books)
        tracks=[trace(c,points if h==0 else [points[(h-1)//2]],detector,dist)
                for h,c in enumerate(codes)]
        data.append([meta,tracks])
        if len(data)%36==0:
            print(which,len(data),round(time.monotonic()-start,1),flush=True)
            save()
    save()

def counts(codes):
    return dict(zip(FIELDS,[sum(t>=1 for t in codes),sum(t>=2 for t in codes),
        codes.count(2),codes.count(3),codes.count(4)]))

def tail(laws,losses):
    ways=[1]
    expected=Fraction()
    for a,b in laws:
        expected+=Fraction(a,b)
        if a==0: continue
        ways=[(b-a)*v+a*u for v,u in zip(ways+[0],[0]+ways)]
    return dict(expected=float(expected),p=sum(ways[losses:])/sum(ways))

def stats(rows,h):
    scores=[]
    clean=[]
    laws=[]
    nbad=0
    for meta,tracks in rows:
        old,new=tracks[0],tracks[h+1]
        if old[0]<0 or new[0]<0:
            nbad+=1
            continue
        a=old[2][h//2][0]
        b,law=new[2][0]
        clean.append(a)
        scores.append(b)
        if law: laws.append(law)
    c=counts(scores)
    losses=c['direct_loss']+c['composed_loss']
    return dict(n=len(rows),unresolved=nbad,edited=c,clean=counts(clean),
                new_miss=sum(x>0 and y==0 for x,y in zip(clean,scores)),
                joint_margin=sum(x>=2 and y>=2 for x,y in zip(clean,scores)),
                joint_final=sum(x==y==4 for x,y in zip(clean,scores)),
                null=tail(laws,losses) if len(laws)==c['margin_presence'] and not nbad else None)

def summary():
    sets=[json.loads((s.OUT/f'edit{i}.json').read_text()) for i in range(2)]
    rows=sets[0]['rows']+sets[1]['rows']
    assert len({meta[0]+10000000*meta[2] for meta,t in rows})==len(rows)
    out=dict(n=len(rows),seconds=[d['seconds'] for d in sets],verified=sum(t[1] for m,ts in rows for t in ts),
             retries=[sum(m[k] for m,ts in rows) for k in (1,2)])
    for h,name in enumerate(MENU):
        out[name]=dict(all=stats(rows,h))
        for label,single in (('single',True),('multiple',False)):
            group=[r for r in rows if (r[0][-1][h//2]==1)==single]
            sub=stats(group,h)
            sub.pop('null')
            out[name][label]=sub
    print(out)
    write('edit_summary.json',out)

if __name__=='__main__':
    if sys.argv[1]=='summary': summary()
    else: shard(int(sys.argv[1]))
