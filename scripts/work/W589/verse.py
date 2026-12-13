"""Kalevala homophone generators and paired rekeyed negatives for W589."""
import re, unicodedata, json, time, sys
from pathlib import Path
from collections import Counter
from fractions import Fraction
from statistics import mean
from test_flanks import inputs, rng, draw, matrices, score, perm, OUT, K, legal, joins
from replay import digraphs, paths, groupings
from dose import calls, mapped, count

def book(lang):
    edition={'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]
    text=Path('data/reference_texts/kalevala_'+edition+'.txt').read_text('utf-8-sig')
    if lang=='EN':
        chunks=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',text.split('\nEPILOGUE\n')[0])[1:]
        chunks=[c.lstrip().split('\n',1)[1] for c in chunks]
    else:
        chunks=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                        text.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
    poems=[''.join(c for c in unicodedata.normalize('NFC',p).upper() if c.isalpha()) for p in chunks]
    assert len(poems)==50 and min(map(len,poems))>136
    alpha=sorted(set(''.join(poems)))
    freq=Counter(''.join(poems[:16]))
    seats={c:2 for c in alpha}
    assert sum(seats.values())<=83
    while sum(seats.values())<83:
        seats[max(alpha,key=lambda c:Fraction(freq[c],seats[c]+1))]+=1
    return poems,seats

def sample(lang,i,poems,seats,lengths):
    r=rng(lang+'-window',i)
    runos=r.sample(range(16,50),9)
    starts=[r.randrange(len(poems[k])-n+1) for k,n in zip(runos,lengths)]
    sources=[poems[k][s:s+n] for k,s,n in zip(runos,starts,lengths)]
    ranks=list(K)
    rng(lang+'-pool',i).shuffle(ranks)
    pools={c:[ranks.pop() for _ in range(n)] for c,n in seats.items()}
    key={a:c for c,g in pools.items() for a in g}
    assert len(key)==83
    twin=perm([[a for a in K if a!=66]],rng(lang+'-twin',i))
    return sources,pools,key,twin

def encode(sources,pools,key,r,cycle):
    y=[]
    for src in sources:
        m=[66]
        if cycle: offsets={c:r.randrange(len(g)) for c,g in pools.items()}
        for c in src:
            g=pools[c]
            if cycle:
                j=offsets[c]
                if g[j]==m[-1]: j=(j+1)%len(g)
                a=g[j]
                offsets[c]=(j+1)%len(g)
            else:
                a=r.choice([v for v in g if v!=m[-1]])
            m.append(a)
        assert legal(m) and ''.join(key[a] for a in m[1:])==src
        y.append(m)
    return y

def twin_of(y,h):
    return [m if k%2==0 else [h[a] for a in m] for k,m in enumerate(y)]

def same(L,R,key):
    return sum(n*R[1-d].get((a,b),0) for d in [0,1] for (a,b),n in L[d].items()
               if key[a]==key[b])

def check(y,f,e,key,obs,alias):
    assert paths(digraphs(y,f))==obs
    mm=joins(y,e)
    assert list(map(len,mm))==obs
    assert sum(key[a]==key[b] for m in mm for _,a,b,_ in m)==alias

def experiment(y,f,e,key,h,arm,i):
    twin=twin_of(y,h)
    assert all(legal(m) and m[0]==66 for m in twin)
    inv={a:j for j,a in enumerate(h)}
    assert twin_of(twin,inv)==y
    packets=[y,twin]
    refs=[[[],[],[]] for _ in packets]
    oracle=[[],[]]
    groups=[groupings(z,f)[0] for z in packets]
    gram=[matrices(z,e) for z in packets]
    for j in range(199):
        z=draw(y,f,rng(arm+'-N',199*i+j))
        for t,u in enumerate([z,twin_of(z,h)]):
            L,R=matrices(u,e)
            obs=score(L,R)
            alias=same(L,R,key)
            refs[t][0].append(obs)
            oracle[t].append(alias)
            if j==0: check(u,f,e,key,obs,alias)
            for k,tag in enumerate(['P','Q']):
                pi=perm(groups[t][k],rng(arm+'-'+str(t)+tag,199*i+j))
                v=mapped(*gram[t],pi)
                if j==0: assert v==paths(digraphs(packets[t],f),pi)
                refs[t][1+k].append(v)
    out=[]
    for t,(L,R) in enumerate(gram):
        obs=score(L,R)
        a=same(L,R,key)
        check(packets[t],f,e,key,obs,a)
        out.append(dict(obs=sum(obs),alias=a,counts=count(obs,refs[t])[0],
                        oracle=1+sum(v>=a for v in oracle[t]),alias_mean=mean(oracle[t]),
                        means=[mean(map(sum,r)) for r in refs[t]]))
    return out

def summary(rows):
    for mode in ['cycle','iid']:
        for t in (0,1):
            a=[d[mode][t] for d in rows]
            print(mode,t,list(map(sum,zip(*(calls(u['counts']) for u in a)))),
                  sum(u['oracle']<=10 for u in a),
                  [mean(u[k] for u in a) for k in ['obs','alias','alias_mean']],
                  list(map(mean,zip(*(u['means'] for u in a)))),flush=True)

def main(lang):
    start=time.monotonic()
    x,f,e,_=inputs()
    lengths=[len(m)-1 for m in x]
    poems,seats=book(lang)
    print(lang,seats,flush=True)
    rows=[]
    for i in range(128):
        sources,pools,key,h=sample(lang,i,poems,seats,lengths)
        d={}
        for mode in ['cycle','iid']:
            arm=lang+'-'+mode
            y=encode(sources,pools,key,rng(arm,i),mode=='cycle')
            d[mode]=experiment(y,f,e,key,h,arm,i)
        rows.append(d)
        if (i+1)%16==0: print(lang,i+1,time.monotonic()-start,flush=True)
    summary(rows)
    out=dict(seconds=time.monotonic()-start,seats=seats,rows=rows)
    (OUT/('verse_'+lang+'.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]: main(lang)
