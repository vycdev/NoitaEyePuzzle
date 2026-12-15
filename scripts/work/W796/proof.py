"""Small event-coordinate certificates for the signed endpoint bounds."""
import json
import sys
import time
from collections import defaultdict
import core as c


def events(rows,B,f,d,stop):
    for i,r in enumerate(rows):
        path = [0]
        for t,g in enumerate(r[f:stop],f):
            yield (i,t),g,path
            x = B.index(g)
            path.append(path[-1]+(1 if c.plus(x,d) else -1))


def pack(rows,S,B,d,f):
    # For paths with the same projection keep inclusion-minimal histories.
    by = [dict() for _ in S]
    for e,g,path in events(rows,B,f,d,f+48):
        h = path[-1]
        q = B.index(g)
        positions = {0:q}
        for z in range(max(path)):
            positions[z+1] = S.index(positions[z])
        for z in range(min(path),0):
            if z not in positions:
                v=q
                for _ in range(-z):
                    v=S[v]
                positions[z]=v
        p = positions[h]
        hset = frozenset(positions[n] for n in path[1:])
        if not any(w<=hset for w in by[p]):
            by[p] = {w:x for w,x in by[p].items() if not hset<w}
            by[p][hset]=e
    chosen = []
    for cyc in c.m.cycles(S):
        spans = {}
        for u in cyc:
            for a,x in by[u].items():
                for b,y in by[S[u]].items():
                    assert a|b
                    spans[a|b]=(x,y)
        best = []
        for i in range(len(cyc)):
            ix = {p:j for j,p in enumerate(cyc[i:]+cyc[:i])}
            line = []
            for arc,pair in spans.items():
                points = list(map(ix.get,arc))
                x,y = min(points),max(points)
                if y-x+1==len(arc):
                    line.append((y,x,pair))
            use = []
            last = -1
            for y,x,pair in sorted(line):
                if x>last:
                    use.append(pair)
                    last=y
            if len(use)>len(best):
                best=use
        chosen.extend(best)
    return chosen


def band(rows,B,d,f):
    data = [(e,g,path[-1],min(path),max(path)) for e,g,path in events(rows,B,f,d,None)]
    maxwidth = max(hi for _,_,_,_,hi in data)-min(lo for _,_,_,lo,_ in data)+1
    best = None
    for width in range(1,maxwidth+1):
        for L in range(1-width,1):
            H = L+width-1
            by = {}
            pairs = {}
            for e,g,h,lo,hi in data:
                if L<=lo and hi<=H:
                    by[g,h]=e
                    if (g,h-1) in by:
                        pairs[g]=(by[g,h-1],e)
                    if (g,h+1) in by:
                        pairs[g]=(e,by[g,h+1])
            val = (len(pairs)+width-1)//width
            if best is None or val>best[0]:
                best = (val,L,H,list(pairs.values()))
        if width*best[0]>=83:
            break
    return best


def build():
    records = {}
    for i,(j,d,f) in enumerate(c.CELLS[:24]):
        B = c.BASE[j!=0]
        p = pack(c.W.EYES,c.MOVES[j],B,d,f)
        z = band(c.W.EYES,B,d,f)
        records[c.LABELS[i]] = dict(disjoint=p,height=z)
    c.m.dump('proof.json',records)


def check():
    # Direct physical walks from the base-five trigrams. Do not use the
    # minimizers or interval-packing code to verify the certificates.
    proofs = json.loads((c.OUT/'proof.json').read_text())
    rows = c.m.scalar.load_trigrams()
    assert set(proofs)==set(c.LABELS[:24])
    a,b = [],[]
    for label,info in proofs.items():
        j,d,f = c.CELLS[c.LABELS.index(label)]
        B,state = c.m.scalar.shuffle([9,82,83][j])
        S,_ = c.m.scalar.shuffle(82,state)
        positive = set([B[::2],B[1::2],B[:41],B[41:]][d])
        blocked = set()
        for pair in info['disjoint']:
            union = set()
            sites = []
            for i,t in pair:
                assert 0<=i<9 and f<=t<f+48
                g = rows[i][t]
                deck = B
                for symbol in rows[i][f:t]:
                    if symbol in positive:
                        deck = [deck[j] for j in S]
                    else:
                        v = [0]*83
                        for r,y in enumerate(deck):
                            v[S[r]]=y
                        deck=v
                    union.add(deck.index(g))
                sites.append(deck.index(g))
            assert union and S[sites[0]]==sites[1] and union.isdisjoint(blocked)
            blocked.update(union)
        a.append(len(info['disjoint']))
        val,lo,hi,pairs = info['height']
        glyphs = set()
        assert lo<=0<=hi
        for pair in pairs:
            names = []
            heights = []
            for i,t in pair:
                assert 0<=i<9 and f<=t<len(rows[i])
                names.append(rows[i][t])
                h = 0
                for u in rows[i][f:t]:
                    h+=1 if u in positive else -1
                    assert lo<=h<=hi
                heights.append(h)
            assert names[0]==names[1] and names[0] not in glyphs
            assert abs(heights[0]-heights[1])==1
            glyphs.add(names[0])
        assert (val-1)*(hi-lo+1)<len(glyphs)<=val*(hi-lo+1)
        b.append(val)
    print('disjoint',a,'arbitrary',b)


if __name__=='__main__':
    tic = time.monotonic()
    if sys.argv[1]=='build':
        build()
    check()
    print('elapsed',time.monotonic()-tic)
