"""Batch 32 C. Run from repository root with python3 -B."""
import hashlib
import json
import random
import sys
import time
import unicodedata
from collections import Counter
from itertools import combinations, groupby, product, zip_longest
from pathlib import Path

sys.path.insert(0, 'scripts/work/W483')
from screen import inputs, pattern
from blocks import physical
sys.path.remove("scripts/work/W483")

OUT = Path('results/work/W664')
WORDS = tuple(tuple(unicodedata.normalize("NFC", s).upper().split())
              for s in ("HAHMO VOI SANOA", "THIS SEEMS DANGEROUS"))
assert all(w.isalpha() for track in WORDS for w in track)
TEXT = tuple(map(''.join, WORDS))
ARMS = list(product(('letter','word'), range(2), range(2)))


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W664|{arm}|{i}'.encode()).digest(),'big'))


def panels():
    body, stops = inputs()
    assert physical() == (body, stops)
    alphabet = sorted(set(sum(body.values(), [])))
    assert len(alphabet) == 83 and alphabet[66] == 66
    return {n[0].upper()+n[-1]:tuple(alphabet.index(x) for x in v) for n,v in body.items()}


def windows(packet):
    for n,v in packet.items():
        for s in range(1,len(v)-30):
            yield n,s,v[s:s+31]


def weave(words, kind, lead):
    streams = words if kind=='word' else tuple(map(''.join, words))
    return [(lang,x) for pair in zip_longest(*streams,fillvalue='')
            for lang in (lead,1-lead) for x in pair[lang]]


def tokens(events, tagged):
    return [(lang if tagged else None,x,k%2)
            for x,run in groupby(events,lambda e:e[1]) for k,(lang,_) in enumerate(run)]


def route(kind, lead):
    sizes = ((5,3,5),(4,5,9)) if kind=='word' else ((1,)*13,(1,)*18)
    return tuple(i for j in range(len(sizes[0])+len(sizes[1]))
                 for i in (lead,1-lead) if j<len(sizes[i]) for _ in range(sizes[i][j]))


def separate(seq, path):
    return [tuple(x for x,l in zip(seq,path) if l==i) for i in (0,1)]


def replay(words, arm):
    kind,lead,tagged = arm
    path = route(kind,lead)
    tracks = tuple(map(''.join,words))
    queues = [iter(x) for x in tracks]
    line = ''.join(next(queues[l]) for l in path)
    assert tuple(map(''.join,separate(line,path))) == tracks
    flags = [0]*31
    for j in range(1,31):
        if line[j]==line[j-1]:
            flags[j] = 1-flags[j-1]
    return {(j,i) for j in range(31) for i in range(j)
            if line[i]==line[j] and flags[i]==flags[j] and (not tagged or path[i]==path[j])}


def edges(seq):
    seen, pairs = {}, set()
    for j,x in enumerate(seq):
        pairs.update((j,i) for i in seen.setdefault(x,[]))
        seen[x].append(j)
    return pairs


def check_hit(w, t, path, words):
    # Recover the two local orderings and compare all intra/inter-track pairs.
    seq = sum(separate(w,path),())
    ref = sum(separate(t,path),())
    assert all((seq[i]==seq[j])==(ref[i]==ref[j]) for i,j in combinations(range(31),2))
    assert tuple(''.join(x[1] for x in row) for row in separate(t,path)) == tuple(map(''.join,words))
    return separate(w,path)


def templates(words):
    rows = []
    for arm in ARMS:
        events = weave(words,*arm[:2])
        t = tokens(events,arm[-1])
        ref = replay(words,arm)
        assert edges(t)==ref
        rows.append((t,pattern(t),ref))
    return rows


def scan(packet,words,detail=False):
    ts = templates(words)
    scores = [0]*8
    hist = [Counter() for _ in ARMS]
    best = [[] for _ in ARMS]
    for n,s,w in windows(packet):
        p,e = pattern(w),edges(w)
        for a,(t,q,f) in enumerate(ts):
            assert (p==q)==(e==f)
            if p==q:
                scores[a]+=1
                check_hit(w,t,route(*ARMS[a][:2]),words)
            if detail:
                k = next((j for j in range(31) if p[j]!=q[j]),31)
                j,i = min(e^f,default=(31,None))
                assert j==k
                hist[a][k]+=1
                if k==max(hist[a]):
                    if best[a] and best[a][0]['prefix']<k:
                        best[a].clear()
                    best[a].append(dict(panel=n,start=s,prefix=k,
                        conflict=None if k==31 else [i,j,w[i],w[j],t[i],t[j]]))
    if not detail:
        return scores
    return [dict(arm=arm,classes=len(set(t)),required_pairs=len(f),
                 cross_pairs=sum(route(*arm[:2])[i]!=route(*arm[:2])[j] for j,i in f),
                 hits=scores[a],prefix_histogram=hist[a],longest=best[a],
                 woven=''.join(x[1] for x in t), flags=[i for i,x in enumerate(t) if x[2]])
            for a,(arm,(t,q,f)) in enumerate(zip(ARMS,ts))]


def plants(packet):
    out=[]
    for a,(t,q,f) in enumerate(templates(WORDS)):
        path=route(*ARMS[a][:2])
        for r in range(3):
            rand=rng('plant',3*a+r+1)
            n=list(packet)[(3*a+r)%9]
            v=packet[n]
            s=(1,(len(v)-30)//2,len(v)-31)[r]
            left,right=separate(t,path)
            if a%2:
                u,b=next((x,y) for x in left for y in right
                         if all({t[j-1],t[j]}!={x,y} for j in range(1,31)))
            else:
                u=b=next(x for x in left if x in right)
            while True:
                names=rand.sample(range(83),32)
                w=tuple(names[x] for x in q)
                bad=tuple((w[t.index(u)] if a%2 else names[-1]) if path[i] and t[i]==b
                          else x for i,x in enumerate(w))
                if all(all(x!=y for x,y in zip(z,z[1:])) for z in
                       (v[s-1:s]+w+v[s+31:s+32],v[s-1:s]+bad+v[s+31:s+32])):
                    break
            assert list(map(pattern,separate(w,path)))==list(map(pattern,separate(bad,path)))
            for wire,ok in ((w,True),(bad,False)):
                z = v[:s]+wire+v[s+31:]
                row=scan({n:z},WORDS,True)[a]
                assert (any(x['start']==s and x['prefix']==31 for x in row['longest']))==ok
                assert (edges(wire)==f)==ok
            out.append([a,n,s,'merge' if a%2 else 'split',u,b])
    return out


def draw(packet, rand):
    p={}
    tries=0
    for n,v in packet.items():
        x=list(v[1:])
        while True:
            tries+=1
            rand.shuffle(x)
            if all(a!=b for a,b in zip([66]+x,x)):
                p[n]=(66,*x)
                break
    return p,tries


def scramble(rand):
    d={}
    for track in WORDS:
        for w in track:
            if w not in d:
                d[w]=''.join(rand.sample(w,len(w)))
    return tuple(tuple(d[w] for w in track) for track in WORDS)


def main():
    start=time.monotonic()
    p=panels()
    checks=plants(p)
    rows=scan(p,WORDS,True)
    null={}
    tries=0
    tails={}
    for arm in ('N','text'):
        h=Counter()
        for i in range(1,1000):
            r=rng(arm,i)
            v,k=draw(p,r) if arm=='N' else (p,0)
            tries+=k
            counts=scan(v,WORDS if arm=='N' else scramble(r))
            h[tuple(counts)]+=1
        null[arm]=[[list(c),k] for c,k in h.items()]
        for t in (0,1):
            obs=sum(row['hits'] for row in rows[t::2])
            tails[arm+str(t)]=(1+sum(k for c,k in h.items() if sum(c[t::2])>=obs))/1000
    adj={}
    for i,k in enumerate(sorted(tails,key=tails.get)):
        adj[k]=min(1,max([tails[k]*(4-i)]+list(adj.values())))
    result=dict(lengths={n:len(v)-1 for n,v in p.items()},arms=rows,controls=checks,
                null=null,draws=tries,p=tails,holm=adj,seconds=time.monotonic()-start)
    (OUT/'primary.json').write_text(json.dumps(result,indent=2)+'\n')
    for row in rows:
        print(row['arm'],row['classes'],row['required_pairs'],row['cross_pairs'],
              row['hits'],len(row['longest']),row['longest'][0])
    print(null,tries,tails,adj,result['seconds'])


if __name__=='__main__':
    main()
