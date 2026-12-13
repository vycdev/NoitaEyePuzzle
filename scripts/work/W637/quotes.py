"""Outer cropping and ending loss. No deletion inside the four-letter stem."""
from screen import sources,base,OUT,info,NAMES,rng,pattern
from replay import windows,read,prefix,tokens
from anchor import candidates
import json,time,itertools as it
from collections import Counter,defaultdict

def forms(w,h,arm):
    first=sum(map(len,w[:h]));last=first+4
    s=list(range(sum(map(len,w))))
    if arm=='words':
        ids=[j for j,v in enumerate(w) for c in v]
        return [tuple(i for i in s if (ids[i]!=h and mask>>ids[i]&1) or first<=i<last+k)
                for k in range(3) for mask in range(64) if not mask>>h&1]
    if arm=='bare':del s[last:last+2]
    return [tuple(s[i:j]) for i in range(first+1) for j in range(last,len(s)+1)]

def build(v,m,h,arm):
    s,f=pattern(v,m)
    if arm=='bare':
        w=v[:];w[h]=w[h][:4]
        j=sum(map(len,w[:h+1]))
        assert pattern(w,m)[0]==s[:j]+s[j+2:]
    return [(I,[s[i] for i in I],[f[i] for i in I]) for I in forms(v,h,arm)]

def census(segments,rows):
    hits=[]
    sizes=[0]*len(rows)
    cache={}
    for ids,t,f in segments:
        l=len(t)
        if l not in cache:
            index=defaultdict(list)
            for p,k,x in windows(rows,l):index[tuple(base.code(x))].append((p,k,x))
            cache[l]=index
        for p,row in enumerate(rows.values()):sizes[p]+=len(row)+1-l
        for p,k,x in cache[l][tuple(base.code(t))]:hits.append((ids,t,f,p,k,x))
    return sizes,hits

def passes(a,b):
    ids,t,f,p,i,x=a;js,u,g,q,j,y=b
    if base.code(t+u)!=base.code(x+y):return 0
    return 1+int(info((t,f),(u,g))['qualifies'])

def direct(w,m,arm,rows,anchors):
    choices=[]
    for group,h in zip(w,[2,0]):
        words=tokens(group,m)
        cut=sum(map(len,group[:h]))
        choices.append([(ids,[words[i] for i in ids],ids.index(cut),
                        [not cut<=i<cut+6 for i in ids]) for ids in forms(group,h,arm)])
    def local(arr,p,i):
        row=rows[p]
        for ids,v,d,f in arr:
            k=i-d
            if k<0 or k+len(ids)>len(row):continue
            y=row[k:k+len(ids)]
            if prefix(v,y)==len(v):yield ids,v,f,k,y
    hits=[]
    for p,i,q,j,z in anchors:
        for a,t,f,h,x in local(choices[0],p,i):
            for b,u,g,k,y in local(choices[1],q,j):
                if prefix(t+u,x+y)!=len(t+u):continue
                outside=sum(flag and v in {c for c,r in zip(t,f) if r} for v,flag in zip(u,g))
                hits.append((p,h,a,q,k,b,1+int(outside>=2)))
    return sorted(hits)

def solve(w,m,arm,rows,anchors):
    (L,X),(R,Y)=[census(build(v,m,h,arm),rows) for v,h in zip(w,[2,0])]
    menu=sum(L)*sum(R)-sum(i*j for i,j in zip(L,R))
    joins=0;hits=[]
    index=defaultdict(list)
    for b in Y:index[tuple(b[5][:4])].append(b)
    for a in X:
        ids,t,f,p,i,x=a
        offset=ids.index(12)
        for b in index[tuple(x[offset:offset+4])]:
            js,u,g,q,j,y=b
            if p==q:continue
            joins+=1;grade=passes(a,b)
            if grade:hits.append((p,i,ids,q,j,js,grade))
    assert sorted(hits)==direct(w,m,arm,rows,anchors)
    qualified=[e for e in hits if e[-1]==2]
    def length(e):return len(e[2])+len(e[5])
    return dict(menu=menu,locals=[len(X),len(Y)],stem_join=joins,exact=len(hits),
                qualified=len(qualified),best=max(map(length,qualified),default=0),
                example=max(qualified,key=length,default=None),hist=Counter(map(length,qualified)))

def plants(w,m):
    for i in range(1,25):
        r=rng('short'+str(m),i)
        mode=['bare','words'][i%2]
        seq=[build(v,m,h,mode) for v,h in zip(w,[2,0])]
        while True:
            a,b=[r.choice(opts) for opts in seq]
            if info(a[1:],b[1:])['qualifies']:break
        names=dict(zip(dict.fromkeys(a[1]+b[1]),r.sample(range(83),83)))
        x,y=[[names[c] for c in s[1]] for s in (a,b)]
        assert passes((*a,'P',0,x),(*b,'Q',0,y))==2
        assert prefix(a[1]+b[1],x+y)==len(x+y)

if __name__=='__main__':
    start=time.monotonic();w=sources()[1];rows=read()
    X=windows(rows,4);anchors=candidates(X,X)
    out={}
    for m in range(2):
        plants(w,m)
        for arm in ['crop','bare','words']:
            z=solve(w,m,arm,rows,anchors)
            print(m,arm,z,flush=True)
            out[arm+str(m)]=z
    out['seconds']=time.monotonic()-start
    (OUT/'quotes.json').write_text(json.dumps(out,indent=1)+'\n')
