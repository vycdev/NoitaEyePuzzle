"""Independent CSV replay and cross-only relaxation."""
import csv, json, time, itertools
from collections import Counter, defaultdict
from pathlib import Path
out=Path('results/work/W621')
panels='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def read():
    d={k:[] for k in panels}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index'])>=2:
                d[r['message'][0].upper()+r['message'][-1]].append(int(r['value']))
    return d


def split(words,lock,w):
    seq=[]; free=[]
    for i,word in enumerate(words.split()):
        while word:
            v,word=word[:w],word[w:]
            seq.append(v)
            free.append(i!=lock)
    return [[v,i%2] for v,g in itertools.groupby(seq) for i in range(len(list(g)))],free


def prefix(s,y):
    for i in range(len(s)):
        for j in range(i):
            if (s[i]==s[j])!=(y[i]==y[j]): return i
    return len(s)


def census(s,d):
    windows=[]
    for p,row in d.items():
        for i in range(len(row)+1-len(s)):
            w=row[i:i+len(s)]
            windows.append((p,i,w,prefix(s,w)))
    return windows


def edges(s,t,f,g):
    return [(i,j) for i,v in enumerate(s) for j,u in enumerate(t) if v==u and f[i] and g[j]]


def predicted(w,z,e):
    return sum(w[i]==z[j] for i,j in e)


def independent(a,b,e):
    # Join postings by observed label for each demanded pair of offsets.
    idx=defaultdict(list)
    for k,(q,_,z,_) in enumerate(b):
        for j in {j for _,j in e}: idx[j,z[j]].append((k,q))
    counts=Counter()
    for l,(p,_,w,_) in enumerate(a):
        for i,j in e:
            for k,q in idx[j,w[i]]:
                if p!=q: counts[l,k]+=1
    return counts


def audit(w,ref,d):
    s,f=split('JOISTA SALPA SAATAISIHIN LUJA LUKKO TUOTAISIHIN',4,w)
    t,g=split('LUKOT LUOJAN LONKAHUTA TAKASALVAT POIKKI TAITA',0,w)
    assert [s,t]==ref['tokens']
    a,b=census(s,d),census(t,d)
    assert all(str(k) in r['histogram'] and r['histogram'][str(k)]==n
               for v,r in [(a,ref['A']),(b,ref['B'])] for k,n in Counter(x[-1] for x in v).items())
    assert max(x[-1] for x in a)<len(s) and max(x[-1] for x in b)<len(t)
    # Check both intact and broken class transfer on synthetic anonymous names.
    e=edges(s,t,[True]*len(s),[True]*len(t))
    h=edges(s,t,f,g)
    assert [list(p) for p in e]==ref['ab']['pairs']
    assert [list(p) for p in h]==ref['ab']['clean']
    for i,j in h:
        z=[None if v==s[i] else v for v in t]
        for group in (e,h):
            assert predicted(s,t,group)==len(group)>predicted(s,z,group)
    ce=independent(a,b,e); ch=independent(a,b,h)
    hist=Counter(); clean=Counter(); both=Counter(); joint=0
    best=[-1,-1]; at=[None,None]
    for l,(p,i,x,k) in enumerate(a):
        for r,(q,j,y,m) in enumerate(b):
            if p==q: continue
            # A local contradiction terminates either joint prefix before the seam.
            both[k,m]+=1
            u,v=predicted(x,y,e),predicted(x,y,h)
            assert ce[l,r]==u and ch[l,r]==v
            hist[u]+=1; clean[v]+=1
            for n,c in enumerate((u,v)):
                if c>best[n]:
                    best[n]=c
                    at[n]=[p,i,q,j]
            if u==len(e):
                joint+=all((s[ii]==t[jj])==(xx==yy) for ii,xx in enumerate(x) for jj,yy in enumerate(y))
    assert sum(hist.values())==ref['n']
    return dict(demands=[len(e),len(h)],fulfilled=[hist,clean],best=best,first=at,
                exact_cross=joint,prefixes={f'{i},{j}':n for (i,j),n in both.items()})


if __name__=='__main__':
    start=time.monotonic()
    d=read()
    arms=json.loads((out/'link.json').read_text())['arms']
    rows=[audit(i,arm,d) for i,arm in enumerate(arms,1)]
    data=dict(arms=rows,seconds=time.monotonic()-start)
    print(data)
    (out/'replay.json').write_text(json.dumps(data,indent=1)+'\n')
