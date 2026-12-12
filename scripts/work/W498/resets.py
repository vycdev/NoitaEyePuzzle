"""Finite reset search. A set of panels is encoded by nine bits."""
from collections import Counter
import json
import time
from screen import OUT, ORDERS, FACT, IDEA, DIR, IDS, ENDS, NAMES, read, rng, shuffle, holm
from replay import getpacket

FIXED = [ORDERS.index(x) for x in (FACT,IDEA)]
INDEX = {o:i for i,o in enumerate(ORDERS)}
BITS = [bin(i).count('1') for i in range(512)]
SHORT = {o[:3]:i for i,o in enumerate(ORDERS) if o[-1]=='R'}


def suffixes(x):
    recency = []
    pos = [[] for _ in range(83)]
    for i in range(len(x)-1,-1,-1):
        v=x[i]
        if pos[v]:
            recency.remove(v)
        recency.insert(0,v)
        pos[v].append(i)
        for mode,keys in enumerate((IDS,recency)):
            if mode:
                ids = [(pos[keys[h]],d) for h,d in IDS.items() if h<len(keys)]
            else:
                ids = [(pos[h],d) for h,d in IDS.items() if pos[h]]
            first = ''.join(d for _,d in sorted((p[-1],d) for p,d in ids))
            second = ''.join(d for _,d in sorted((p[-2],d) for p,d in ids if len(p)>=2))
            stream = ''.join(d for _,d in sorted((j,d) for p,d in ids for j in p))
            yield i,mode,(first,second,stream)


def direct(x):
    for i in range(len(x)):
        y = x[i:]
        for mode in (0,1):
            alphabet = sorted(set(y),key=y.index) if mode else list(range(83))
            s = ''.join(' URDL'[alphabet.index(v)//5] for v in y if alphabet.index(v) in (5,10,15,20))
            yield i,mode,(''.join(dict.fromkeys(s)),''.join(d for h,d in enumerate(s) if s[:h].count(d)==1),s)


def solve(packet,save=False):
    m = min(map(len,packet))
    complete = [[[0]*m for o in ORDERS] for _ in range(6)]
    partial = [[[0]*m for o in ORDERS] for _ in range(6)]
    possible = [[0]*24 for _ in range(6)]
    allowed = [[0]*24 for _ in range(6)]
    witness = [[{} for o in ORDERS] for _ in range(6)]
    for h,x in enumerate(packet):
        bit = 1<<h
        for i,mode,ws in suffixes(x):
            for j,w in enumerate(ws):
                k = 3*mode+j
                if len(w)==3 and w in SHORT:
                    r=SHORT[w]
                    if i<m:
                        partial[k][r][i]|=bit
                elif len(w)>=4 and w[:4] in INDEX and w[4:]==w[:-4]:
                    r=INDEX[w[:4]]
                    if i<m:
                        complete[k][r][i]|=bit
                    possible[k][r]|=bit
                else:
                    continue
                allowed[k][r]|=bit
                if save:
                    witness[k][r].setdefault(NAMES[h],{}).setdefault('full' if len(w)>=4 else 'partial',[]).append(i)
    scores,rows = {},{}
    for k in range(6):
        label = ('literal','local')[k//3]+'/'+ENDS[k%3]
        for style in ('common','free'):
            counts,universal = [],[]
            for r,o in enumerate(ORDERS):
                if style=='common':
                    c = complete[k][r]
                    p = partial[k][r]
                    best = BITS[max(c,key=BITS.__getitem__)]
                    constrained = max((BITS[a] for a,b in zip(c,p) if a|b==511),default=-1)
                else:
                    best = BITS[possible[k][r]]
                    constrained = best if allowed[k][r]==511 else -1
                counts.append(best)
                universal.append(constrained)
                if save:
                    rows.setdefault(style+'/'+label,{})[o] = dict(best=best,universal=constrained)
                    if style=='common':
                        rows[style+'/'+label][o]['ties']=[i for i,v in enumerate(c) if BITS[v]==best]
                    else:
                        rows[style+'/'+label][o].update(witness=witness[k][r],
                            impossible=[n for n in NAMES if n not in witness[k][r]])
            scores[style+'/'+label] = [counts[r] for r in FIXED]+[max(counts)]
    return scores,rows


def verify(packet,rows):
    data = []
    for x in packet:
        d = {(i,mode):ws for i,mode,ws in direct(x)}
        assert d=={(i,mode):ws for i,mode,ws in suffixes(x)}
        data.append(d)
    m = min(map(len,packet))
    for label,orders in rows.items():
        style,arm,end = label.split('/')
        for o,rec in orders.items():
            status = []
            for x,d in zip(packet,data):
                col = []
                for i in range(len(x)):
                    w = d[i,int(arm=='local')][ENDS.index(end)]
                    full = len(w)>=4 and all(ch==o[t%4] for t,ch in enumerate(w))
                    partial = o==w+'R'
                    col.append(2 if full else int(partial))
                status.append(col)
            if style=='free':
                z = [max(col) for col in status]
                assert rec['impossible']==[k for k,s in zip(NAMES,z) if not s]
                u = z.count(2) if min(z)>0 else -1
                b = z.count(2)
            else:
                zz = list(zip(*status))
                b = max(z.count(2) for z in zz)
                assert rec['ties']==[i for i,z in enumerate(zz) if z.count(2)==b]
                u = max((z.count(2) for z in zz if min(z)>0),default=-1)
            assert (b,u)==(rec['best'],rec['universal'])


def controls():
    x = list(range(21))+[5,20,15,10]
    # The last allocation (20) differs from the first return (5).
    for y in (x,x[:-2]+[10,15],list(range(20))):
        packet = [x]*8+[y]
        _,rows = solve(packet,True)
        verify(packet,rows)
        a = rows['common/local/return'][FACT]
        assert a['best']==(9 if y==x else 8)
        if len(y)<21:
            assert a['universal']==-1
    print('reset controls passed',flush=True)


def main():
    start = time.monotonic()
    controls()
    p=read()
    obs,rows=solve(list(p.values()),True)
    verify(getpacket(),rows)
    hist = {k:[Counter() for _ in range(3)] for k in obs}
    for i in range(999):
        draw=shuffle(p,rng('N',i))
        line,_=solve(list(draw.values()))
        for k,vals in line.items():
            for n,h in zip(vals,hist[k]):
                h[n]+=1
    tails = {k+'/'+o:(1+sum(v for z,v in h.items() if z>=n))/1000 for k,vals in obs.items()
             for o,n,h in zip((FACT,IDEA,'best'),vals,hist[k])}
    adj = holm(tails)
    for k,vals in obs.items():
        print(k,vals,[rows[k][o]['universal'] for o in (FACT,IDEA)]+[max(z['universal'] for z in rows[k].values())],
              [v for a,v in tails.items() if a.startswith(k+'/')])
    print('minimum adjusted',min(adj.values()),'time',time.monotonic()-start)
    (OUT/'resets.json').write_text(json.dumps(dict(rows=rows,obs=obs,hist=hist,p=tails,holm=adj))+'\n')


if __name__=='__main__':
    main()
