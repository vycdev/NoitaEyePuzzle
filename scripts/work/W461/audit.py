"""Independent replay and exact conditional calibration, no additional fits."""
from collections import Counter, defaultdict
from ctypes import CDLL, c_int
from fractions import Fraction
from itertools import groupby
from math import comb
from random import Random
import json, re, subprocess, time, unicodedata
from pathlib import Path
import source as s
from run import write

def distance_detector():
    target=s.WORK/'distance.dylib'
    subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                    '-O3','-dynamiclib','scripts/work/W461/distance.cpp','-o',str(target)],check=True)
    lib=CDLL(str(target))
    def discover(c):
        out=(c_int*(5*4096))()
        n=lib.distances((c_int*1027)(*sum(c,[])),(c_int*9)(*map(len,c)),out,4096)
        assert 0<=n<=4096
        return sorted([out[i:i+5] for i in range(0,n*5,5)])
    return discover

def read_book(lang):
    path={'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]
    lines=Path('data/reference_texts/kalevala_'+path+'.txt').read_text(encoding='utf-8-sig').splitlines()
    a,b=[i for i,x in enumerate(lines) if x.startswith(('*** START OF','*** END OF'))]
    raw=unicodedata.normalize('NFKD',' '.join(lines[a+1:b]).lower())
    clean=''.join(c for c in raw if not unicodedata.combining(c))
    text=' '.join(re.findall('[a-z]+',clean))
    return [26 if c==' ' else ord(c)-97 for c in text[len(text)//4:3*len(text)//4]]

def restore(book,row,windows):
    rng=Random(s.derive(row['master'],'source'))
    offsets=iter(row['offsets'])
    def passage():
        off=next(offsets)
        assert off==rng.randrange(len(book)-136)
        return book[off:off+136]
    text=[passage()[:]]*9
    for d,groups in s.NODES:
        used=set()
        for ids in groups:
            seq=passage()
            if seq[d] in used:
                seq[d]=rng.choice(sorted(set(range(27))-used))
            used.add(seq[d])
            for i in ids:
                text[i]=text[i][:d]+seq[d:]
    assert next(offsets,None) is None
    text=[r[:n] for n,r in zip(s.L,text)]
    return s.graph_copy(text,windows)

def circular(text,k):
    sites,q,moves=k
    changed=[x for x,v in enumerate(moves[-1]) if v!=x]
    assert len(changed)==16
    c=[]
    for body in text:
        deck=q[:]
        line=[]
        for t,x in enumerate(body):
            line.append(deck[(t+sites[x])%83])
            if x==26:
                values=[deck[(t+1+moves[-1][h])%83] for h in changed]
                for h,v in zip(changed,values):
                    deck[(t+1+h)%83]=v
        c.append(line)
    return c

def expand(ws):
    return [set(zip([(i,x) for x in range(a,a+n)],[(j,y) for y in range(b,b+n)]))
            for i,a,j,b,n in ws]

def convolution(a,b):
    out=Counter()
    for x,m in a.items():
        for y,n in b.items():
            out[x+y]+=m*n
    return out

def exact_tail(laws):
    # Accumulate nonnegative false counts with integer weights. Truncate
    # already impossible sums. Upper and lower brackets use directed rounding.
    target=sum((Fraction(b,n) for _,n,b in laws),Fraction())
    exact={}
    for probs,n,b in laws:
        assert sum(probs.values())>0
        exact[n]=convolution(exact.get(n,{0:1}),probs)
    base=sum(Fraction(min(p),n) for n,p in exact.items())
    target-=base
    assert target>=0
    scale=10**6
    cutoff=int(target*scale)
    denom=1
    dist={0:1}
    slack=0
    for n,p in sorted(exact.items(),key=lambda z:len(z[1])):
        denom*=sum(p.values())
        lo=min(p)
        if len(p)>1: slack+=1
        weights={(x-lo)*scale//n:v for x,v in p.items()}
        dist={x:v for x,v in convolution(dist,weights).items() if x<=cutoff}
    lower=sum(v for x,v in dist.items() if x+slack<=cutoff)
    if cutoff==0: lower=dist[0]
    return [lower/denom,sum(dist.values())/denom]

def check(row,book,detector,laws,bins):
    windows=s.FULL if row['kind']=='plant' else []
    text=restore(book,row,windows)
    k=s.key(row['master']+100000*row['attempt'])
    c=circular(text,k)
    assert s.legal(c) and detector(c)==row['raw']
    truth=lambda e:text[e[0][0]][e[0][1]]==text[e[1][0]][e[1][1]]
    direct=set().union(*expand(windows))
    raw=expand(row['raw'])
    margin=[set(sorted(x)[4:-4]) for x in raw]
    final=expand(row['final'])
    sets={}
    for name,spans in zip(('raw','margin','final'),(raw,margin,final)):
        edges=set().union(*spans)
        sets[name]=edges
        t=sum(map(truth,edges))
        assert dict(windows=len(spans),occ=sum(map(len,spans)),pairs=len(edges),
                    true=t,false=len(edges)-t,direct=len(edges&direct))==row['counts'][name]
    remain=sets['margin'].copy()
    sizes=list(map(len,margin))
    for step in row['steps']:
        lost={((i,a),(j,b)) for i,a,j,b in step['lost']}
        assert lost<=remain and sum(map(truth,lost))==step['true']
        assert len(lost&direct)==step['direct']
        remain-=lost
        for i,n in step['removed']: sizes[i-1]-=n
        bins[step['kind']].update(steps=1,zero=int(not lost),true=step['true'],
                    false=len(lost)-step['true'],direct=step['direct'],
                    occ=sum(x[1] for x in step['removed']))
    assert remain==sets['final'] and sizes==list(map(len,final))
    for name,a,b in [('margin','raw','margin'),('total','raw','final'),('conflict','margin','final')]:
        if not sets[b]: continue
        spans=raw if a=='raw' else margin
        sig=lambda e:tuple(i for i,w in enumerate(spans) if e in w)
        strata=[]
        prob={0:1}
        for _,group in groupby(sorted(sets[a],key=sig),sig):
            g=set(group)
            n,t,k=len(g),sum(map(truth,g)),len(g&sets[b])
            strata.append([n,t,k,sum(map(truth,g&sets[b]))])
            mass={f:comb(n-t,f)*comb(t,k-f) for f in range(max(0,k-t),min(k,n-t)+1)}
            assert sum(mass.values())==comb(n,k)
            prob=convolution(prob,mass)
        test=row['tests'][name]
        assert sorted(test['strata'])==sorted(strata)
        assert all(len(sets[b])-x in prob for x in test['draws'])
        laws[name].append((prob,len(sets[b]),row['counts'][b]['false']))

def main():
    start=time.monotonic()
    detector=distance_detector()
    books={x:read_book(x) for x in ('EN','FI')}
    receipt={}
    for kind in ('plant','control'):
        rows=json.loads((s.OUT/(kind+'.json')).read_text())
        laws=defaultdict(list)
        bins=defaultdict(Counter)
        gains=Counter()
        for r in rows:
            check(r,books[r['lang']],detector,laws,bins)
            a,b=[r['counts'][h] for h in ('margin','final')]
            for k in ('true','direct'):
                diff=b[k]*a['pairs']-a[k]*b['pairs']
                gains[k+('+' if diff>0 else '-' if diff<0 else '=')]+=1
        receipt[kind]=dict(packets=len(rows),cuts=bins,gains=gains,
                           tails={k:exact_tail(v) for k,v in laws.items()})
    receipt['seconds']=time.monotonic()-start
    print(receipt)
    write('audit.json',receipt)

if __name__=='__main__': main()
