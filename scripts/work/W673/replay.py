"""Audit the entire natural order shuffle menu and real draw menu independently."""
import csv
import json
import time
from main import OUT, P, S, A, COL, UNIQUE, corpus, M, targets, save

def panel_check():
    data = {n:[] for n in corpus.NAMES}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            v = data[record['message']]
            assert int(record['index'])==len(v)
            v.append(int(record['value']))
    for name in data:
        assert data[name] == M[name]['values']
        assert data[name] == [t['value'] for t in corpus.triangles(M[name]['rows'])]
    return sum(map(len,data.values()))

def interval(i,j):
    # The p odd grid contains no half-integer ties.
    return (max(1,((2*j-1)*P)//(2*i)+1),min(P-1,((2*j+1)*P)//(2*i)))

def indexes(tail):
    # Where must a requested card be immediately before it is drawn?
    # Walk its initial slot through the earlier transpositions.
    js=[]
    for v in reversed(tail):
        for t,j in enumerate(js):
            if v==82-t:
                v=j
            else:
                assert v!=j
        assert v<=82-len(js)
        js.append(v)
    return js

def solve(tail):
    js=indexes(tail)
    windows=[interval(82-i,j) for i,j in enumerate(js)]
    (a,b),(c,d)=windows[:2]
    inv=pow(A,-1,P)
    counts=[b-a+1]+[0]*8
    seeds=[]
    for wraps in range(a*A//P,b*A//P+1):
        start=max(a,(wraps*P+c+A-1)//A)
        stop=min(b,(wraps*P+d)//A)
        counts[1]+=max(0,stop-start+1)
        for t in range(start,stop+1):
            s=t*A-P*wraps
            for z,(l,h) in enumerate(windows[2:],2):
                s=(s*A)%P
                if s<l or s>h:
                    break
                counts[z]+=1
            else:
                seeds.append(t*inv%P)
    return dict(j=js,counts=counts,seeds=sorted(seeds))

def stream_hits(seed):
    # Generate one forward sequence from a direct modular jump. Search for
    # reversed targets too, with first position translated back to t.
    h=2176
    s=seed*pow(A,-h,P)%P
    states=[]
    for _ in range(2*h+1):
        states.append(s)
        # Schrage factorization
        s=16807*(s%127773)-2836*(s//127773)
        if s<0:
            s+=P
    assert states[h]==seed
    seen={}
    hits=[]
    for group,name,v,ranges in targets():
        for lo,hi in ranges:
            n=hi-lo+1
            if min(v)<lo or max(v)>hi:
                continue
            if n not in seen:
                seen[n]=dict(F=bytes(int((s/P)*n) for s in states),
                             R=bytes(round((s/P)*(n-1)) for s in states),
                             D=bytes(int(s*4.656612875e-10*n) for s in states))
            for law,b in seen[n].items():
                for direction in [-1,1]:
                    target=bytes(x-lo for x in v[::direction])
                    start=0
                    while True:
                        at=b.find(target,start)
                        if at<0:break
                        t=at-h+(len(v)-1 if direction<0 else 0)
                        start=at+1
                        if abs(t)>2048:continue
                        if group=='A4' and (t,direction) not in [(83,1),(0,-1)]:continue
                        hits.append((name,lo,hi,law,t,direction))
    return sorted(hits)

def run():
    t=time.monotonic()
    size=panel_check()
    natural={k:solve(v) for k,v in UNIQUE.items()}
    deals=json.loads((OUT/'deals.json').read_text())
    for k,r in natural.items():
        assert r['seeds']==sorted(h['seed'] for h in deals['hits'] if h['natural'] and h['k']==k)
    for h in deals['hits']:
        assert h['seed'] in solve([COL[h['k']][i] for i in h['order']])['seeds']
    streams=json.loads((OUT/'streams.json').read_text())
    real=stream_hits(S)
    assert real==sorted((h['target'],h['lo'],h['hi'],h['rule'],h['t'],h['direction']) for h in streams['hits'])
    print(size,'checked. Real hits',real,flush=True)
    save('replay.json',dict(checked_trigrams=size,ordered_deals=natural,streams=real,seconds=time.monotonic()-t))

if __name__=='__main__':run()
