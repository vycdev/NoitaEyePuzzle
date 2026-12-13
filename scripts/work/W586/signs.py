"""Enumerate whole-word signs. Article anchors supply an independent necessary condition."""
from collections import defaultdict,Counter
from itertools import permutations,groupby,combinations,product
from time import perf_counter
import json
from list_test import NOUNS,ORDERS,OUT,data,code,rng,shuffle,legal
from replay import raw

WORDS = ('IN','ON','UNDER','THE')+NOUNS
ROWS = [('IN','POND'),('IN','TREE'),('ON','LEDGE'),('UNDER','SUN')]


def spellings(one,bits,order):
    table = {w:chr(33+i) if bits>>i&1 else w for i,w in enumerate(WORDS)}
    parts = []
    for r,k in enumerate(order):
        prep,noun = ROWS[k]
        s = str(r)+('','ONE','@')[one]+table[prep]+table['THE']+table[noun]
        out = ''
        for c in s:
            out += c.lower() if out.endswith(c) else c
        parts.append(out)
    return parts


def other(one,bits,order):
    locations = ['IN THE POND','IN THE TREE','ON THE LEDGE','UNDER THE SUN']
    ans,anchors = [],[]
    for slot,k in enumerate(order):
        v = [slot]+[[],list('ONE'),['one']][one]
        for word in locations[k].split():
            if word=='THE':
                anchors.append(len(v))
            v.extend([word] if bits&(1<<WORDS.index(word)) else list(word))
        ans.append([(c,i%2) for c,g in groupby(v) for i,_ in enumerate(g)])
    return ans,anchors


def chunks(p,d,lengths):
    if not d:
        n = sum(lengths)
        for j,y in enumerate(p):
            for a in range(1,len(y)-n+1):
                yield (j,a),y[a:a+n]
    else:
        for j in range(6):
            for a in range(1,14):
                yield (j,a),b''.join(p[j+i][a:a+n] for i,n in enumerate(lengths))


def pairs(t):
    return [(i,j) for i,j in combinations(range(len(t)),2) if t[i]==t[j]]


def indexed(p):
    table = {}
    counts = Counter()
    hits = []
    patterns = set()
    for one,bits,i in product(range(3),range(256),range(24)):
        parts = spellings(one,bits,ORDERS[i])
        t = ''.join(parts)
        c = code(t)
        for d in (0,1):
            lengths = tuple(map(len,parts)) if d else (len(t),)
            k = d,lengths
            if k not in table:
                idx = defaultdict(list)
                for pos,x in chunks(p,d,lengths):
                    idx[code(x)].append(pos)
                table[k] = idx
            patterns.add((k,c))
            counts[one,d]+=78 if d else sum(len(y)-len(t) for y in p)
            for pos in table[k].get(c,()):
                hits.append((one,bits,i,d,*pos))
    return counts,hits,len(patterns)


def replay(q):
    counts,anchors = Counter(),Counter()
    hits = []
    # Precompute starts for every exact separation of the article role.
    splits,joined = {},{}
    for one,bits,i in product(range(3),range(256),range(24)):
        parts,a = other(one,bits,ORDERS[i])
        t = sum(parts,[])
        n = len(t)
        assert code(t)==code(''.join(spellings(one,bits,ORDERS[i])))
        offs = tuple(a[r]+sum(map(len,parts[:r])) for r in range(4))
        key = (n,offs)
        if key not in joined:
            u,v,w,z = offs
            joined[key] = [(j,s) for j,x in enumerate(q) for s in range(1,len(x)-n+1)
                           if x[s+u]==x[s+v]==x[s+w]==x[s+z]]
        if tuple(a) not in splits:
            u,v,w,z = a
            splits[tuple(a)] = [(j,s) for j in range(6) for s in range(1,14)
                                if q[j][s+u]==q[j+1][s+v]==q[j+2][s+w]==q[j+3][s+z]]
        counts[one,0]+=1018-9*(n-1)
        counts[one,1]+=6*13
        for d,starts in enumerate((joined[key],splits[tuple(a)])):
            anchors[one,d]+=len(starts)
            for j,s in starts:
                if d:
                    x = [q[j+r][s+k] for r,part in enumerate(parts) for k in range(len(part))]
                else:
                    x = q[j][s:s+n]
                if pairs(x)==pairs(t):
                    hits.append((one,bits,i,d,j,s))
    return counts,anchors,hits


def controls(p):
    for i in range(24):
        g = rng('signs',i)
        one,d = i%3,i%2
        bits = [0,255,g.randrange(256)][(i//6)%3]
        j = g.randrange(6 if d else 9)
        t = spellings(one,bits,ORDERS[i])
        u,a = other(one,bits,ORDERS[i])
        s = 1 if i//6%2==0 else (13 if d else len(p[j])-len(''.join(t)))
        z = shuffle(p,g)
        cells = [(j+l,s+k) for l,part in enumerate(t if d else [''.join(t)]) for k in range(len(part))]
        while True:
            names = sorted(set(''.join(t)))
            lut = dict(zip(names,g.sample(range(83),len(names))))
            x = list(map(bytearray,z))
            for (r,k),c in zip(cells,''.join(t)):
                x[r][k]=lut[c]
            y = list(map(bytearray,x))
            y[j][s]=lut['1']
            if all(map(legal,x+y)):
                break
        for packet,positive in [(x,True),(y,False)]:
            found = [pos for pos,row in chunks(tuple(map(bytes,packet)),d,list(map(len,t)))
                     if code(row)==code(''.join(t))]
            assert ((j,s) in found)==positive
            assert (pairs([packet[r][k] for r,k in cells])==pairs(sum(u,[])))==positive


def main():
    start = perf_counter()
    p,_ = data()
    controls(p)
    counts,hits,n = indexed(p)
    b,anchors,otherhits = replay(raw())
    assert b==counts and hits==otherhits
    print(counts,anchors,n,len(hits),hits[:5])
    def named(c):
        return {str(k):v for k,v in c.items()}
    (OUT/'signs.json').write_text(json.dumps(dict(menu=named(counts),anchors=named(anchors),patterns=n,hits=hits,
                                                seconds=perf_counter()-start),indent=1)+'\n')

if __name__=='__main__':
    main()
