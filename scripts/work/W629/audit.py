"""Replay all primary nulls via previous-occurrence distance codes."""
from collections import Counter, defaultdict
from itertools import product
import time, json, random, hashlib
from replay import OUT, data, pattern, intro, tail, failure


def generator(label,i):
    return random.Random(int(hashlib.sha256(('W629|%s|%d'%(label,i)).encode()).hexdigest(),16))


def make(mode,i):
    r=generator(mode,i)
    parts=intro+tail
    if mode=='letters':
        repl={}
        for h in (0,2,3,1):
            for word in parts[h].split():
                if word not in repl:
                    seq=list(word)
                    if i: r.shuffle(seq)
                    repl[word]=''.join(seq)
        parts=[' '.join(repl[z] for z in part.split()) for part in parts]
    elif i:
        for j,s in enumerate(parts):
            w=s.split()
            r.shuffle(w)
            parts[j]=' '.join(w)
    return [pattern([p]+parts[2:],mode) for p in parts[:2]]


def shuffle(x,i):
    r=generator('N',i)
    y={}
    for p,row in x.items():
        while True:
            z=list(row)
            r.shuffle(z)
            if z[0]!=66 and all(z[j-1]!=z[j] for j in range(1,len(z))): break
        y[p]=z
    return y


def dist(v):
    d={}
    a=[]
    for j,k in enumerate(v):
        a.append(j-d.get(k,j))
        d[k]=j
    return a


def find(x,t):
    # A previous occurrence before the window is a first occurrence here.
    expect=dist(t)
    hits=defaultdict(list)
    for p,row in x.items():
        v=dist(row)
        for i in range(len(row)-len(t)+1):
            for j,k in enumerate(expect):
                step=v[i+j]
                if (step if step<=j else 0)!=k: break
            else:
                hits[i].append((p,row[i:i+len(t)]))
    return hits


def check(x,t):
    a,b=t
    f,g=find(x,a),find(x,b)
    count=0
    cross=[]
    for i in sorted(f.keys()&g.keys()):
        for (p,u),(q,v) in product(f[i],g[i]):
            if p==q: continue
            count+=failure(a+b,u+v)[1]==len(a+b)
            if len(a)==12:
                new=u[1]==v[0]
                article=u[0]==v[8]
                fixed=sum(x==y for x,y in zip(u[5:],v[5:]))
                cross.append([p,q,i+1,new,article,fixed])
    return count,cross


def plants(a,b):
    # Repeat for every exclusive pair and every shared type.
    tests=Counter()
    for x,y in product(sorted(set(a)-set(b)),sorted(set(b)-set(a))):
        v=[x if k==y else k for k in b]
        assert dist(b)==dist(v) and failure(a+b,a+v)[2]=='merged'
        tests['merged']+=1
    for z in sorted(set(a)&set(b)):
        v=['!' if k==z else k for k in b]
        assert dist(b)==dist(v) and failure(a+b,a+v)[2]=='lost'
        tests['lost']+=1
    return tests


def main():
    start=time.monotonic()
    x=data()
    out={}
    for mode in ('letters','words'):
        t=make(mode,0)
        tests=plants(*t)
        n,cross=check(x,t)
        assert not n and len(cross)==(25 if mode=='words' else 0)
        totals=Counter()
        for i in range(1,1000):
            totals['N']+=check(shuffle(x,i),t)[0]
            totals['text']+=check(x,make(mode,i))[0]
        assert sum(totals.values())==0
        out[mode]=dict(plants=tests,cross=cross,totals=totals)
        print(mode,tests,Counter(tuple(row[3:]) for row in cross),totals)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/'audit.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__': main()
