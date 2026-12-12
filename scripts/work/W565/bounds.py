"""Diagnostic bounds from observed equalities only. No key construction."""
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from screen import (OUT, anchors, code, compile_pair, legal, load, menu, replay,
                    rng, token, total, windows, RULES)


def cover(x,y):
    # A vertex cover deletes at least one endpoint of every inconsistent pair.
    adj=[0]*len(x)
    for i,j in combinations(range(len(x)),2):
        if (x[i]==x[j])!=(y[i]==y[j]):
            adj[i]|=1<<j
            adj[j]|=1<<i

    @lru_cache(None)
    def cost(mask):
        if not mask:
            return 0
        # The first connected component can be processed independently.
        part=front=mask & -mask
        while front:
            u=front & -front
            front^=u
            add=adj[u.bit_length()-1] & mask & ~part
            part|=add
            front|=add
        if part!=mask:
            return cost(part)+cost(mask^part)
        i=max((i for i in range(len(x)) if mask>>i & 1),
              key=lambda k:bin(adj[k]&mask).count('1'))
        nb=adj[i]&mask
        if not nb:
            return 0
        # Ignore cell i, or retain it and ignore all its neighbors.
        rest=mask^(1<<i)
        return min(1+cost(rest),bin(nb).count('1')+cost(rest^nb))

    value=cost(sum(1<<i for i,n in enumerate(adj) if n))
    cost.cache_clear()
    return value


def bounds(x,y):
    assert len(x)==len(y)
    rows=defaultdict(Counter)
    for a,b in zip(x,y):
        rows[a][b]+=1
    weak=len(x)-sum(max(r.values()) for r in rows.values())
    counts=Counter(b for r in rows.values() for b in r)
    # Private columns cannot interfere across rows. State only needs shared columns.
    dp={0:0}
    for r in rows.values():
        private=max((n for b,n in r.items() if counts[b]==1),default=0)
        nxt={m:v+private for m,v in dp.items()}
        for b,n in r.items():
            if counts[b]>1 and n>private:
                bit=1<<b
                for m,v in dp.items():
                    if not m&bit:
                        nxt[m|bit]=max(nxt.get(m|bit,0),v+n)
        dp=nxt
    exact=len(x)-max(dp.values())
    assert weak<=exact==cover(x,y)
    return weak,exact


def positive(wires,atlas):
    records=[]
    for c in range(24):
        key,pair=list(menu())[c%8]
        row=atlas[c%18]
        a,b=row['bodies']
        (s,t),(u,v)=row['coordinates']
        k=[0,row['length']-1,row['length']//2][c//8]
        anchor=(a,s+k,b,u+k)
        ok,pattern,shape=compile_pair(pair)
        assert ok
        gen=rng('endpoint',c)
        labels=gen.sample([r for r in range(83) if r!=wires[a][0]],len(set(pattern))+1)
        w=dict(wires)
        split=len(pair[0][0])
        for (panel,pivot),(word,h),seq in zip((anchor[:2],anchor[2:]),pair,
                                              (pattern[:split],pattern[split:])):
            arr=list(wires[panel])
            i=pivot-h
            arr[i:i+len(word)]=[labels[v] for v in seq]
            for z in (i-1,i+len(word)):
                if 0<z<len(arr):
                    arr[z]=next(r for r in range(83) if r not in arr[z-1:z+2] and r!=labels[-1])
            assert legal(arr)
            w[panel]=tuple(arr)
        # Disrupt the first E of TEXT. Leave both IS pairs and all spaces intact.
        panel,pivot=anchor[2:] if key[-1]=='0' else anchor[:2]
        idx=pivot-pair[int(key[-1]=='0')][1]+1
        sites=anchors(atlas)
        totals=[]
        for error in (0,1):
            if error:
                arr=list(w[panel])
                arr[idx]=labels[-1]
                assert legal(arr)
                w[panel]=tuple(arr)
            assert w[a][s+k:s+k+2]==w[b][u+k:u+k+2]
            seq=windows(w,anchor,shape)
            assert bounds(pattern,seq)==(error,error)
            assert replay(w,anchor,pair)==(error==0)
            assert (code(seq)==pattern)==(error==0)
            all_hits,_=total(w,sites,RULES)
            direct=sum(replay(w,p,pair2) for _,pair2 in menu() for p in sites
                       if w[p[0]][p[1]:p[1]+2]==w[p[2]][p[3]:p[3]+2])
            assert all_hits==direct
            totals.append(all_hits)
        records.append([key,row['id'],k,*totals])
    return records


def conditioned(left,right,i,j):
    # Equality-only relabeling on the compared windows. Each forced swap is a
    # permutation, so it leaves the partition of the right side unchanged.
    for offset in range(2):
        u,v=left[i+offset],right[j+offset]
        right=tuple(u if h==v else v if h==u else h for h in right)
    assert left[i:i+2]==right[j:j+2]
    return left+right


def run():
    start=time.monotonic()
    wires,atlas=load()
    records=positive(wires,atlas)
    sites=anchors(atlas)
    ext=json.loads((OUT/'extension.json').read_text())
    intr=json.loads((OUT/'interrupted.json').read_text())
    out={'controls':records}
    orientations=list(sites)+[(b,y,a,x) for a,x,b,y in sites]
    supports=[(a,x,b,y) for a,x,b,y in orientations if any(t[6]==y for t in intr[b]['any']['supports'])]
    out['gaps_at_I']=[len(supports),sum(wires[a][x]==wires[b][y] for a,x,b,y in supports)]
    for word,d in ext['local'].items():
        if word.startswith('TEXT'):
            history=defaultdict(Counter)
            for s in wires.values():
                for h in range(1,len(s)-len(word)+1):
                    for tag,v in zip(('weak','exact'),bounds(token(word),s[h:h+len(word)])):
                        history[tag][v]+=1
            out[word]=dict(history)
        else:
            if word.endswith('ME'):
                out[word+'_inherited']=len(set(map(tuple,d['exact'])) &
                                            set(map(tuple,ext['local'][word+'LT']['exact'])))
        h=word.index('IS')
        known=set(map(tuple,d['exact']))
        out[word+'_atlas']=sum((a,x-h) in known for a,x,_,_ in orientations)
    for key,pair in menu():
        (l,i),(r,j)=pair
        ok,pattern,shape=compile_pair(pair)
        hist=defaultdict(Counter)
        rates=Counter()
        for p in sites:
            s=windows(wires,p,shape)
            for tag,v in zip(('weak','exact'),bounds(pattern,s)):
                hist[tag][v]+=1
            a,b=s[:len(l)],s[len(l):]
            glued=conditioned(a,b,i,j)
            rates['full']+=code(glued)==pattern
            local=True
            for text,part in ((l,a),(r,b)):
                letters=[(t,v) for t,v in zip(token(text),part) if t[0]!=' ']
                tx,vals=zip(*letters)
                good=code(tx)==code(vals)
                local &= good
                rates['hide' if text.startswith('TEXT') else 'wall']+=good
            rates['both']+=local
        out[key]={**hist,'rates':dict(rates)}
    out['seconds']=time.monotonic()-start
    (OUT/'bounds.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    run()
