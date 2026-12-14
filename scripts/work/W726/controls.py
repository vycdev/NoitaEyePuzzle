"""Finite models checked by exhaustive generation; bilingual planted controls."""
from collections import Counter
import itertools as it
import re
import random
import string
import time
import unicodedata
from check726 import Replay
from closure import Trace
from inputs726 import w, checked, decks, forward, start, atlas, dump


def patterns(n,s=()):
    if len(s)==n:
        yield s
    else:
        for i in range(max(s,default=-1)+2):
            yield from patterns(n,s+(i,))


def tiny(m,length,d,ps):
    # Generate every 2-letter table on reachable histories, modulo absorbing
    # the initial clock into every output. C and T are both enumerated.
    count = Counter()
    sites = list(it.product(range(2), range(length)))
    def history(x,t):
        return ((-1,)*d+x[:t])[-d:] if d else ()
    texts = list(it.product((0,1), repeat=2*length))
    contexts = sorted({history(x,t) for x in texts for t in range(length)})
    rows = list(it.permutations(range(m),2))
    hits = {'C':{},'T':{}}
    for ix,text in enumerate(texts):
        names = [contexts.index(history(text[i*length:],t)) for i,t in sites]
        for table in it.product(rows,repeat=len(contexts)):
            base = tuple(table[h][x] for h,x in zip(names,text))
            count['table_text'] += 1
            hits['C'][base] = hits['C'].get(base,0) | 1<<ix
    for base,bits in hits['C'].items():
        for tail in it.product(range(m),repeat=length-1):
            obs = tuple((v+k)%m for v,k in zip(base,((0,)+tail)*2))
            hits['T'][obs] = hits['T'].get(obs,0) | bits
    masks = []
    for pat in patterns(len(sites)):
        edges = [(j,pat.index(i)) for j,i in enumerate(pat) if j!=pat.index(i)]
        allowed = sum(1<<ix for ix,text in enumerate(texts)
                      if all(text[j]==text[k] for j,k in edges))
        masks.append(([(sites[j],sites[k]) for j,k in edges],allowed))
    for obs in it.product(range(m),repeat=len(sites)):
        data = [obs[:length],obs[length:]]
        tr = Trace(data,m=m)
        ck = Replay(data,primes=ps,prefix=False)
        for pairs,mask in masks:
            initial = tr.bind(pairs)
            for mode in hits:
                yes = bool(hits[mode].get(obs,0)&mask)
                r,i,_,_,_,_ = tr.solve(initial,d,mode)
                bad = ck.solve(pairs,d,mode)[0]
                assert bool(r)==bool(bad) and not (yes and r), (obs,pairs,mode)
                count['cases'] += 1
                count['reachable' if yes else 'excluded' if r else 'unresolved'] += 1
                count['inverse_conflict'] += int(bool(r) and i>1)
    return dict(count)


def plant():
    rng = random.Random(726)
    at = atlas()
    pairs = sum(at.values(),[])
    counts = Counter()
    # Synthetic panels have independent lengths, verbatim framing and a
    # class-consistent overlay of all 18 shifted intervals and both runs.
    for lang,book,suffix in [('EN',w.KAL_EN,''),('FI',w.KAL_FI,'ÅÄÖ')]:
        letters = string.ascii_uppercase+suffix
        text = unicodedata.normalize('NFC',open(book,encoding='utf8').read()).upper()
        text = re.sub(f'[^{letters}]+',' ',text).strip()
        names = letters+' '
        classes = w.classes(pairs)
        for deck in decks().values():
            for rule in w.YRULES:
                first = start(rule)
                frames = [[n,66,5][:first] for n in deck[74:]]
                for d,mode in it.product((0,1,2,4,12,24,34),'CT'):
                    raw = [rng.randrange(len(text)-128) for _ in frames]
                    pt = [[names.index(c) for c in text[a:a+128]] for a in raw]
                    for group in classes:
                        p,c = group[0]
                        for q,b in group:
                            pt[q][b-first] = pt[p][c-first]
                    assert all(pt[a][u-first]==pt[b][v-first] for (a,u),(b,v) in pairs)
                    k = [rng.randrange(82) for _ in range(128 if mode=='T' else 1)]
                    table = {}
                    ranks = []
                    for row in pt:
                        rr = []
                        for t,x in enumerate(row):
                            h = tuple(([-1]*d+row)[t:t+d])
                            if h not in table:
                                table[h] = rng.sample(range(82),len(names))
                            rr.append((k[t%len(k)]+table[h][x])%82)
                        ranks.append(rr)
                    assert any(len({(v-u)%82 for u,v in zip(a,a[1:])})>1 for a in table.values())
                    msg = forward(deck,rule,ranks,frames)
                    assert checked(deck,rule,msg)==ranks and [a[:first] for a in msg]==frames
                    for i,row in enumerate(ranks):
                        back = []
                        for t,y in enumerate(row):
                            h = tuple(([-1]*d+back)[t:t+d])
                            back.append(table[h].index((y-k[t%len(k)])%82))
                        assert back == pt[i]
                    tr = Trace(ranks,first)
                    ck = Replay(ranks,first)
                    eq = tr.bind(pairs)
                    res = tr.solve(eq,d,mode)
                    assert res[0]==0 and ck.solve(pairs,d,mode)==([],res[1],res[2],res[4])
                    counts[lang+'_'+mode] += 1
                    if d:
                        short = tr.solve(eq,d-1,mode)
                        assert bool(short[0])==bool(ck.solve(pairs,d-1,mode)[0])
                        counts[f'{lang}_{mode}_d{d}_reject_shorter'] += int(bool(short[0]))
    return dict(counts)


if __name__=='__main__':
    t = time.monotonic()
    report = {}
    for m,l,ps,ds in [(2,3,(2,),range(3)),(6,2,(2,3),range(2))]:
        for d in ds:
            report[f'm{m}l{l}d{d}'] = tiny(m,l,d,ps)
            print(report,flush=True)
    report['planted'] = plant()
    print(report['planted'])
    report['seconds'] = round(time.monotonic()-t,3)
    dump('controls.json',report)
