"""Finite and supplied-key controls. No parameter tuning."""
from itertools import product
import random
from time import perf_counter
import independent as verify
import packing as p


def boundaries():
    counts = []
    for low, length in product([False,True], range(4)):
        good = 0
        for seq in product(range(82),repeat=length):
            x = p.unpack(seq,low)
            assert x == verify.convert(seq,low)
            if x is None:
                continue
            assert len(x) == 4*length//3
            # The schedule is supplied independently at each position.
            assert p.pack(x,low,[c==81 for c in seq]) == list(seq)
            good += 1
        counts.append([int(low),length,82**length,good])
    for low in [False,True]:
        for k in (3,7):
            try:
                p.pack([0]*k,low,[0])
            except ValueError:
                continue
            raise AssertionError("three-letter tail accepted")
    return counts


def clash():
    counts = [0,0]
    # Compare constraints to actual enumeration of every schedule, all 81 duplicate choices.
    rng = random.Random(p.SEED)
    for i in range(120):
        rows = [[rng.randrange(4) if rng.random()<.7 else 81 for _ in range(rng.randrange(9))]
                for j in range(3)]
        low = bool(i%2)
        a = list(p.decision(rows, low, 6))
        assert a == list(verify.decision(rows, low, 6))
        for v,(ok,b) in enumerate(a):
            assert ok == all(p.unpack(r,low,v) is not None for r in rows)
            evidence = [(t, int(c==81)) for r in rows for t,c in enumerate(r) if c in (v,81)]
            for per in range(1,7):
                brute = any(all(key[t%per] == val for t,val in evidence)
                            for key in product(range(2),repeat=per))
                assert b[per-1] == brute
                counts[0] += 1
    # Compare same clock, separation p, and p+1 in one / distinct panels.
    for per in range(1,33):
        for v in range(81):
            other = (v+1)%81
            for sep, cross in [(0,True),(per,True),(per,False),(per+1,True),(per+1,False)]:
                pair = [[v], [other]*sep+[81]] if cross else [[v]+[other]*(sep-1)+[81]]
                test = list(p.decision(pair,False,per))[v][1][-1]
                assert test == list(verify.decision(pair,False,per))[v][1][-1] == (sep%per != 0)
                counts[1] += 1
    return counts


def plants(wires,decks,maps):
    rng = random.Random(p.SEED)
    source = p.books()
    assert p.words.normalize_text(' aQXZb  åäö ', p.ALPHA[1]) == 'A B ÅÄÖ'
    panels = extra = zero = chars = packets = 0
    tails = [0]*3
    for (name,start,inv), low, word, lang in product(p.CELLS,[False,True],p.KEYS,[0,1]):
        deck, mapping = decks[name], maps[name][inv]
        a = p.alphabet(lang,word)
        rows = []
        for m in wires:
            head = m[:start]
            L = len(m)-start
            size = 4*L//3
            offset = rng.randrange(len(source[lang])-size+1)
            text = source[lang][offset:offset+size]
            args = (word,lang,low,mapping,deck,head)
            wire = verify.encrypt(text,*args)
            assert p.encoding(text,*args) == wire and len(wire) == len(m)
            codes = p.apply(p.ranks(deck,start,[wire])[0],maps[name][not inv])
            assert p.bit_fail(codes,p.bits(word)) is None
            x = p.unpack(codes,low)
            assert ''.join(a[i] for i in x) == text
            assert verify.decode(codes,low,word) == (None,x)
            rows.append(codes)
            extra += codes.count(81)
            zero += codes.count(0)
            tails[L%3] += 1
            panels += 1
            chars += size
        ok,b = next(p.decision(rows,low))
        assert ok and b[len(word)-1]
        packets += 1
    assert min(extra,zero,*tails)>0
    return dict(packets=packets,panels=panels,zero=zero,extra=extra,tails=tails,characters=chars)


if __name__ == '__main__':
    start = perf_counter()
    results = dict(plants=plants(*p.inputs()),boundaries=boundaries(),clashes=clash())
    results['seconds'] = round(perf_counter()-start,3)
    print(results)
    p.save('controls.json',results)
