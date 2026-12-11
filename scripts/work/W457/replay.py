"""Physical replay and independent receipt audit. Run after screen.py."""
import csv,json
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter
from math import lcm

ROOT=Path("results/work/W457")
def physical():
    data=json.loads(Path('data/derived/messages.json').read_text())['messages']
    digits=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=int(r['digits_base5'],5)
            assert v==int(r['value']) and len(digits[r['message']])==int(r['index'])
            digits[r['message']].append(v)
    out={}
    for name,obj in data.items():
        rows=obj['rows']
        seq=[]
        for a,b in zip(rows[::2],rows[1::2]):
            # Parallel columns of each orientation, then interleave.
            up=[25*x+5*y+z for x,y,z in zip(a[::3],a[1::3],b[::3])]
            down=[25*x+5*y+z for x,y,z in zip(b[2::3],b[1::3],a[2::3])]
            seq.extend(up)
            seq[-len(up):]=[z for p in zip(up,down) for z in p]+up[len(down):]
            assert 3*(len(up)+len(down))==len(a)+len(b)
        assert seq==obj['values']==digits[name]
        out[name[0].upper()+name[-1]]=tuple(seq[1:])
    return out

def main():
    start=perf_counter()
    b=physical()
    doc=json.loads((ROOT/'screen.json').read_text())
    rows=json.loads((ROOT/'scores.json').read_text())
    heads=set()
    witnesses=[]
    assert len(doc['pairs'])==36
    for (a,c),p in zip(combinations(b,2),doc['pairs']):
        xor=[x^y for x,y in zip(b[a],b[c])]
        conflicts=[i for i in range(48) if xor[i]]
        d=conflicts[0]
        heads.add(b[a][:d])
        assert p['pair']==[a,c] and conflicts==p['bad'] and p['d']==d
        assert p['widths']==list(range(conflicts[-1]-d+1,9))
        far=[(j,i) for i,j in combinations(conflicts,2) if j-i>8]
        assert p['second']==min(far,default=(None,None))[0]
        if far:witnesses.append((min(far)[0],a,c))
    j,a,c=min(witnesses,key=lambda z:z[0])
    assert [a,c]==doc['witness']['pair'] and j==doc['witness']['second']
    print('conflict',a,c,[(i,b[a][i],b[c][i]) for i in (doc['witness']['d'],j)])
    for h,v in doc['forks']:
        s=tuple(h)
        expected=defaultdict(list)
        for k,t in b.items():
            if t[:len(s)]==s:expected[str(t[len(s)])].append(k)
        assert expected==v
    assert heads=={tuple(h) for h,v in doc['forks']}
    words=sorted(heads|{h[:-1] for h in heads},key=len)
    freq=Counter(x for t in b.values() for x in t[24:])
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    ranges=[(k,l,r) for row in atlas['rows'] for k,(l,r) in zip(row['bodies'],row['coordinates'])]
    assert len(rows)==1000 and all(len(r)==4*len(words) for r in rows)
    minima=[1000]*1000
    ranks=[]
    for col in zip(*rows):
        # Descending order, last index of a tie.
        tail={v:i for i,v in enumerate(sorted(col,reverse=True),1)}
        ranks.append(tail[col[0]])
        minima=[min(m,tail[v]) for m,v in zip(minima,col)]
    for idx,(word,r) in enumerate(zip(words,doc['words'])):
        n=len(word)
        hits=[]
        c=Counter()
        for k,t in b.items():
            for end in range(24+n,len(t)+1):
                v=t[end-n:end]
                c[v]+=1
                if word==v:
                    hits.append([k,end-n,not any(k==name and l<end and end-n<h for name,l,h in ranges)])
        assert list(word)==r['word'] and hits==r['hits'] and sum(c.values())==r['starts']
        assert r['nonatlas']==len({k for k,i,m in hits if k in ('W2','W3')})
        def f(v):
            u=Counter(v)
            return len(u),lcm(*range(1,n+1))//len(u)*sum(map(freq.get,u))
        obs=[c[word],r['nonatlas']]
        for j in (0,1):
            obs.append(abs(sum((f(v)[j]-f(word)[j])*cnt for v,cnt in c.items())))
        assert obs==rows[0][4*idx:4*idx+4]
        assert [[p,sum(x<=p for x in minima)] for p in ranks[4*idx:4*idx+4]]==r['ranks']
    print('checked',len(words),'words,',len(rows)*len(rows[0]),'rank inputs, seconds',perf_counter()-start)
if __name__=='__main__':main()
