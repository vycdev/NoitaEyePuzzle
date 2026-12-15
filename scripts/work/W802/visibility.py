"""Measure rank survival and attribute collisions using supplied practice readers only."""
import time
from collections import Counter,defaultdict
from verify import c,records

WINDOWS = (0,16,32,48,80)


def track(plain,head,B,K,actual,public):
    # E maps shadow slots to actual slots. It fixes zero. Exchanging the printed
    # glyph with the top in BOTH decks leaves E unchanged. For shadow gather Q,
    # actual old-to-new motion U, secret exchange T, E' = T U E Q.
    R,pairs = K
    deck = c.reset(B,head)
    shadow = deck.copy()
    E = bytearray(c.I)
    clean = bytearray([1]*83)
    for t,letter in enumerate(plain):
        actual_gather,U = actual[t]
        Q,S = public[t]
        u,v = pairs[letter]
        r = R[letter]
        g = deck[r]
        h = shadow.index(g)
        assert E[h]==r and h and (not clean[h] or h==r)
        yield g,h,r,clean[h]
        deck[0],deck[r] = g,deck[0]
        deck = list(actual_gather(deck))
        deck[u],deck[v] = deck[v],deck[u]
        shadow[0],shadow[h] = g,shadow[0]
        shadow = list(Q(shadow))
        E = bytearray(Q(E)).translate(U)
        i,j = E.index(u),E.index(v)
        E[i],E[j] = v,u
        clean = bytearray(Q(clean))
        if actual is public:
            if u!=v:
                clean[u]=clean[v]=0
        else:
            # For the unrelated arm a strike means the entire local motion differs.
            equal = bytearray(Q(c.I)).translate(U)
            i,j = equal.index(u),equal.index(v)
            equal[i],equal[j] = v,u
            for k in range(1,83):
                clean[k] &= equal[k]==k
    assert [deck[x] for x in E]==shadow


def main():
    tic = time.monotonic()
    report = defaultdict(Counter)
    pairs = defaultdict(Counter)
    for row in records('power'):
        tag = row['tag'][:-1]
        l,act,arm,j = row['lang'],int(row['act']),row['arm'],int(row['cell'])
        texts,heads,K,_ = c.draw_packet(tag,l,act/100,j)
        public = c.fixed(j//2)
        actual = public if arm=='T' else c.ops(c.moves(j,c.rng(tag,'other').randrange(1,c.P)))
        key = (l,act,arm)
        clocks = [dict() for _ in range(c.N)]
        for tx,head in zip(texts,heads):
            word = bytearray()
            for t,(g,h,r,clean) in enumerate(track(tx,head,c.base(j),K,actual,public)):
                word.append(g)
                assert clocks[t].setdefault(bytes(word),(h,r,clean))==(h,r,clean)
        seen = Counter()
        genuine = Counter()
        read = Counter()
        num = den = total = 0
        for t,items in enumerate(clocks):
            w = max(k for k in WINDOWS if k<=t)
            v = report[key+(w,)]
            for h,r,z in items.values():
                v['n']+=1
                v['exact']+=h==r
                v['clean']+=z
                if t<48:
                    pairs[key]['equal']+=seen[h]
                    pairs[key]['genuine']+=genuine[h,r]
                    pairs[key]['possible']+=read[r]
                    num+=seen[h]
                    den+=total
            for h,r,z in items.values():
                seen[h]+=1
                genuine[h,r]+=1
                read[r]+=1
                total+=1
        assert (num,den)==(int(row['given_num']),int(row['given_den']))
    c.m.table('visibility.tsv','lang act arm start n exact clean returned'.split(),
              [[*k,v['n'],v['exact'],v['clean'],v['exact']-v['clean']] for k,v in sorted(report.items())])
    c.m.table('genuine.tsv','lang act arm equal genuine possible'.split(),
              [[*k,v['equal'],v['genuine'],v['possible']] for k,v in sorted(pairs.items())])
    print('elapsed',time.monotonic()-tic)


if __name__=='__main__':
    main()
