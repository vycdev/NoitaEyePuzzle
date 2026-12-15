"""Necessary endpoint counts for signed moves. No reader assignment is recovered."""
import itertools
import json
import sys
import time
from collections import defaultdict
import core as c

INF = 100000


def direct(rows,B,S,d):
    # Signed positions indexed by height and original glyph.
    slot = c.m.H.inv(B)
    pos = {0:slot}
    inv = c.m.H.inv(S)
    reach = [set() for _ in S]
    bands = set()
    for row in rows:
        h = 0
        low = high = 0
        for t,g in enumerate(row):
            p = pos[h][g]
            bands.add((g,h,min(0,low),max(0,high)))
            reach[p].add(frozenset(pos[i][g] for i in range(low,high+1)) if t else frozenset())
            h += 1 if c.plus(slot[g],d) else -1
            if h not in pos:
                step = S if h<0 else inv
                pos[h] = [step[y] for y in pos[h+(1 if h<0 else -1)]]
            low,high = (min(low,h),max(high,h)) if t else (h,h)
    return reach,bands


def physical(rows,B,S,d):
    n = len(B)
    # Keep full first-touch histories, without using the interval lemma.
    reach = [set() for _ in S]
    bands = set()
    per = [B[0::2],B[1::2],B[:41],B[41:]][d]
    for row in rows:
        deck = B
        history = [set() for _ in S]
        walk = [0]
        for g in row:
            reach[deck.index(g)].add(frozenset(history[g]))
            bands.add((g,walk[-1],min(walk),max(walk)))
            nextdeck = [0]*n
            if g in per:
                nextdeck = [deck[j] for j in S]
                walk.append(walk[-1]+1)
            else:
                for i,j in enumerate(S):
                    nextdeck[j] = deck[i]
                walk.append(walk[-1]-1)
            deck = nextdeck
            for i,x in enumerate(deck):
                history[x].add(i)
    return reach,bands


def mandatory_hits(reach,S):
    total = 0
    for cyc in c.m.cycles(S):
        constraints = {a|b for p in cyc for a in reach[p] for b in reach[S[p]]}
        if not constraints:
            continue
        atom = min(constraints,key=len)
        if not atom:
            return INF
        # A first selected mark cuts every remaining interval open onto a line.
        best = INF
        for first in atom:
            k = cyc.index(first)
            order = {p:i for i,p in enumerate(cyc[k:]+cyc[:k])}
            line = []
            for arc in constraints:
                if first in arc:
                    continue
                ends = list(map(order.get,arc))
                hi,lo = max(ends),min(ends)
                assert len(arc)==hi-lo+1
                line.append((hi,lo))
            used = 1
            latest = 0
            for hi,lo in sorted(line):
                if lo>latest:
                    latest = hi
                    used+=1
            best=min(best,used)
        total+=best
    return total


def gap_dp(reach,S):
    # No union intervals here. After selecting a mark, a site is forced
    # if some full observed history lacks any mark in the current gap.
    total = 0
    for ring in c.m.cycles(S):
        n = len(ring)
        if all(not reach[p] or not reach[S[p]] for p in ring):
            continue
        room = []
        ring = ring[::-1]
        for i in range(n):
            dist = {p:j for j,p in enumerate(ring[i:]+ring[:i])}
            ready = {}
            for p in ring:
                ready[p] = min((max((dist[y] for y in hist),default=0)
                                for hist in reach[p] if ring[i] not in hist),default=n)
            # If forced neighbors are ready by step d, a new mark must
            # occur by d. Empty histories are forced even at the seam.
            deadline = min(max(ready[p],ready[S[p]]) for p in ring)
            if deadline==0:
                return INF
            room.append(deadline)
        best = n
        for i in range(n):
            dp = [0]+[INF]*n
            for j in range(n):
                for k in range(j+1,min(n,j+room[(i+j)%n])+1):
                    dp[k]=min(dp[k],dp[j]+1)
            best=min(best,dp[n])
        total+=best
    return total


def exhaustive(reach,S):
    for k in range(len(S)+1):
        for chosen in itertools.combinations(range(len(S)),k):
            forced = {p for p,v in enumerate(reach) if any(w.isdisjoint(chosen) for w in v)}
            if all(S[p] not in forced for p in forced):
                return k
    return INF


def unknown(bands):
    # Count glyphs with adjacent heights supported inside each band.
    maxima = 0
    L = min(lo for _,_,lo,_ in bands)
    H = max(hi for _,_,_,hi in bands)
    pairs = defaultdict(list)
    by = defaultdict(set)
    for g,h,lo,hi in bands:
        by[g,h].add((lo,hi))
    for (g,h),paths in by.items():
        for (u,v),(x,y) in itertools.product(paths,by.get((g,h+1),())):
            pairs[g].append((min(u,x),max(v,y)))
    for a in range(L,1):
        for b in range(H+1):
            flags = defaultdict(int)
            for g,h,u,v in bands:
                if u>=a and v<=b:
                    flags[g]|=1<<(h-L)
            same = {g for g,f in flags.items() if f & (f>>1)}
            assert same=={g for g,paths in pairs.items() if any(u>=a and v<=b for u,v in paths)}
            maxima=max(maxima,(len(same)+b-a)//(b-a+1))
    return maxima


def bound(rows,B,S,d,tiny=False):
    reach,bands = direct(rows,B,S,d)
    other,replay = physical(rows,B,S,d)
    assert (reach,bands)==(other,replay)
    v = mandatory_hits(reach,S)
    assert v==gap_dp(other,S)
    if tiny:
        assert v==exhaustive(reach,S)
    free = unknown(bands)
    assert free<=v
    return v,free


def tiny():
    rand = c.rng('interval','tiny')
    count = 0
    for n in range(1,9):
        for i in range(350):
            B,S = rand.sample(range(n),n),rand.sample(range(n),n)
            rows = [[rand.randrange(n) for _ in range(rand.randrange(1,16))]
                    for _ in range(1+i%3)]
            bound(rows,B,S,i%2,True)
            count+=1
    return count


def practice():
    count = 0
    for l,q in [(lang,q) for lang in ['EN','FI'] for q in (0,50,100)]:
        for i,(j,d,f) in enumerate(c.CELLS[:24]):
            rand = c.rng('interval',l,q,i)
            S,B = c.MOVES[j],c.BASE[j!=0]
            text,_,_ = c.W.plaintext(rand,l,'N')
            key = c.key(rand,S,c.m.banks(tuple(S),len(c.W.TEXT[l][1])),q)
            sites = {x for p in key[1] if p for x in p}
            rows = [c.encode(t[f-1:],B,d,key)[0] for t in text]
            for length in (48,None):
                v,z = bound([row[:length] for row in rows],B,S,d)
                assert z<=v<=len(sites)
                count+=1
    return count


def main():
    tic = time.monotonic()
    print('tiny',tiny(),time.monotonic()-tic,flush=True)
    print('practice',practice(),time.monotonic()-tic,flush=True)
    records = []
    for tag,rows,bases in list(c.batch())+[('eyes',c.W.EYES,c.BASE)]:
        for i,(j,d,f) in enumerate(c.CELLS[:24]):
            for cap in (48,None):
                v,z = bound([row[f:][:cap] for row in rows],bases[j!=0],c.MOVES[j],d)
                records.append([tag,c.LABELS[i],cap or 'full',v if v<INF else 'reset',z])
        print(tag,round(time.monotonic()-tic,2),flush=True)
    c.m.table('bounds.tsv',['tag','cell','events','endpoints','free_S'],records)


if __name__=='__main__':
    main()
