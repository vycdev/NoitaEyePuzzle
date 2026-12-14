"""Registry trial and preparation of the two capacity scans."""
from collections import Counter
import hashlib
from time import perf_counter
from common import I, L, ALPH, CELLS, TMP, REG, inputs, registry, naming, clock, machine, save, prepare
from plants749 import enc


def aliases(words):
    ks = {tuple(clock(w)) for w in words}
    shapes = {tuple((x-k[0])%82 for x in k) for k in ks}
    overlap = Counter()
    for k in shapes:
        flags = [d for d in (1,2,3) if len({(a-b)%82 for a,b in zip(k[d:],k)}) == 1]
        if k[4:] == k[:-4]:
            flags.append(4)
        overlap[''.join(map(str,flags)) or 'other'] += 1
    union = 82**3 + 2*82**4 - 3*82**2 + overlap['other']*82
    return dict(words=len(words), streams=len(ks), translate_orbits=len(shapes),
                orbit_membership=overlap, unique_h=union,
                unique_literal={key:len({(tuple(clock(w)),tuple(naming(w,a))) for w in words})
                                for key,a in ALPH.items()})


def trial(c, w, table, K, X, alpha):
    hdr, seq, prev = c.frame_split(w)
    inv = {x:i for i,x in enumerate(X)}
    sp = len(X)-1
    xs, q = [], 0
    code = 'pass'
    for pos, glyph in enumerate(seq):
        j = pos-q
        a, good = table[q][j]
        x = inv.get((a-K[j])%82)
        if x is None:
            code = 'hole'
            break
        if x == sp:
            if j == 0:
                code = 'empty'
                break
            q = pos+1
        elif j == 32 or not good:
            code = 'long' if j == 32 else 'zero'
            break
        xs.append(x)
    # Independent first contradiction from physical ranks and all possible letter values.
    m = machine(c)
    s,g,j = c.stop,prev,0
    emitted = list(hdr)
    for pos,glyph in enumerate(seq):
        u = I.step(s)
        d = I.rounded(82,u)
        rank = m.index_of(g,glyph)
        v = (rank-K[j]-d)%82
        if v not in X:
            assert code=='hole'
            break
        letter = X.index(v)
        if letter==sp:
            if not j:
                assert code=='empty'
                break
            s, jj = c.stop,0
        else:
            if j==32:
                assert code=='long'
                break
            s, jj = m.advance(u,glyph), j+1
            if not s:
                assert code=='zero'
                break
        assert xs[pos] == letter
        g = m.card_at(g,(d+K[j]+X[letter])%82)
        assert g==glyph
        emitted.append(g)
        j=jj
    else:
        pos=len(seq)
        assert code=='pass'
    assert len(xs)==pos and emitted == hdr + enc(c,prev,xs,X,K) == w[:pos+len(hdr)]
    return code, ''.join(alpha[x] for x in xs)


def run(wires, words, audit):
    rows = {}
    complete = []
    failures = bytearray()
    for c in CELLS:
        tables = [L.traces(c, seq, prev) for _,seq,prev in map(c.frame_split,wires)]
        for label, alpha in ALPH.items():
            counts, lens, maxima, deepest = Counter(),Counter(),[0]*9,[]
            best = -1
            for wi, word in enumerate(words):
                K, X = clock(word), naming(word,alpha)
                for pi, (wire,table) in enumerate(zip(wires,tables)):
                    code, text = trial(c,wire,table,K,X,alpha)
                    n = len(text)
                    counts[code]+=1
                    lens[n]+=1
                    maxima[pi] = max(maxima[pi],n)
                    failures.extend((n, ['pass','hole','empty','long','zero'].index(code)))
                    if n>best:
                        deepest, best = [],n
                    if n==best and len(deepest)<3:
                        deepest.append([wi, L.PANELS[pi], text])
                    if code=='pass':
                        complete.append([c.name,label,word,L.PANELS[pi],text])
            rows[c.name+'/'+label] = dict(counts=counts,lengths=lens,maxima=maxima,examples=deepest)
    print('complete',len(complete),'max',max(max(r['maxima']) for r in rows.values()))
    for r in complete:
        print(r)
    return dict(rows=rows, complete=complete, first_sha256=hashlib.sha256(failures).hexdigest(),
                traces=audit)


if __name__ == '__main__':
    t = perf_counter()
    wires,audit = inputs()
    words = registry()
    summary = aliases(words)
    summary.update(source_sha256=hashlib.sha256(REG.read_bytes()).hexdigest(),
                   origins=sum(map(len,words.values())),
                   paired=sum(len(p)==2 and p[0][0]==p[1][0] for p in words.values()),
                   non_ascii=sum(not w.isascii() for w in words),long=sum(len(w)>33 for w in words))
    print(summary)
    res = run(wires, words, audit)
    prepare(wires, words, TMP/'packet.txt')
    res.update(registry=summary, seconds=round(perf_counter()-t,4))
    save('literal',res)
    print(res['seconds'])
