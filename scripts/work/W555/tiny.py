"""Complete tiny output sets by actual deck permutations, quotient by glyph renaming."""
from collections import Counter
import inspect
from itertools import permutations, product
from random import Random
from time import process_time
import held
from maps import maps
from trial import write, utc, R


def encode(n,k):
    # Dimension substitutions only. Return sites directly for independent replay.
    src=inspect.getsource(held.sat)
    src=src.replace('83',str(n)).replace('82',str(n-1)).replace('27',str(k)).replace('26',str(k-1))
    env=vars(held)|dict(complete=lambda packet,move,sites:sites)
    exec(src,env)
    return env['sat']


def canonical(seq):
    labels={}
    return tuple(labels.setdefault(g,len(labels)) for g in seq)


def legal(n,move,bank):
    # No read can duplicate the glyph emitted immediately before it.
    if len(set(bank))!=len(bank) or bank[-1]!=0:
        return False
    after={s-1 for s in bank if s}|{n-1}
    return after.isdisjoint(bank) and n-1 not in {move[s] for s in bank}


def emit(deck,bank,move,rows):
    for row in rows:
        cards=list(deck)
        for t in row:
            yield cards[bank[t]]
            cards.append(cards.pop(0))
            if t==len(bank)-1:
                cards=[cards[i] for i in move]


def suite(n,k,moves,texts):
    start=process_time()
    solve=encode(n,k)
    patterns=sorted({canonical(a) for a in product(range(n),repeat=5)})
    counts=Counter()
    for move in moves:
        banks=[list(b)+[0] for b in permutations(range(1,n),k-1) if legal(n,move,(*b,0))]
        event=dict(move=list(move),witness_sites=[0]*k)
        for seq in texts:
            rows=[seq[:3],seq[3:]]
            possible=set()
            for bank in banks:
                for deck in permutations(range(n)):
                    possible.add(canonical(emit(deck,bank,move,rows)))
                    counts['keys_by_text']+=1
            for pattern in patterns:
                packet=dict(crib=rows,glyphs=[pattern[:3],pattern[3:]])
                ok=pattern in possible
                for candidate in (next(maps(packet,event),None),solve(packet,event)):
                    assert (candidate is not None)==ok,(n,move,rows,pattern,ok,candidate)
                    if candidate:
                        assert legal(n,move,candidate)
                        assert canonical(emit(range(n),candidate,move,rows))==pattern
                counts['SAT' if ok else 'UNSAT']+=1
    return dict(n=n,k=k,patterns=len(patterns),cpu=process_time()-start,**counts)


if __name__=='__main__':
    rng=Random(555)
    a=suite(4,2,permutations(range(4)),list(product(range(2),repeat=5)))
    b=suite(7,3,rng.sample(list(permutations(range(7))),32),[(0,2,1,0,2),(2,0,2,2,0)])
    write(R/'tiny.json',dict(utc=utc(),runs=[a,b]))
