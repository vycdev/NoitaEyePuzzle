"""Small independent verifier for the W826 supplied-tape exclusion.
From root: python3 -B scripts/work/W826/certificate.py PANEL_MASK LAST_RAW_COLUMN
Only public input: trigrams.csv. No library from another job.
"""
import csv
import sys
from itertools import product
from time import process_time


def read(mask,end):
    names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    chosen = [s for i,s in enumerate(names) if mask>>i&1]
    messages = {name:[] for name in chosen}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            if record['message'] not in messages or int(record['index'])>end: continue
            w = messages[record['message']]
            assert int(record['index'])==len(w)
            w.append(int(record['digits_base5'],5))
    assert all(len(w)==end+1 for w in messages.values())
    return list(messages.values())


def stream():
    s = 234899046
    while True:
        s = 16807*s%2147483647
        yield s


def shuffle(draws,n,count):
    # Draw cards by replacing the selected element with the last unused one.
    a,taken = list(range(n)),[]
    for _ in range(count):
        q,r = divmod((len(a)-1)*next(draws),2147483647)
        k = q+int(r>1073741823)
        taken.append(a[k])
        a[k] = a[-1]
        a.pop()
    return a+taken[::-1]


def verify(messages,end):
    splits,impossible = [],[]
    cases = product((9,82,83),(False,True),(27,30),(False,True),(1,3))
    for cid,(stop,inv,A,spread,f) in enumerate(cases):
        s = stream()
        B = shuffle(s,83,min(stop,82))
        if stop==83: next(s)
        rows = []
        for _ in range(A+1):
            q = shuffle(s,82,81)
            cols = [82*j//A if spread else j for j in range(A)]
            rows.append([q.index(x) if inv else q[x] for x in cols])
        digits = [(2*(A-1)*next(s)+2147483647)//4294967294 for _ in range(end+1-f)]
        # For each physical glyph record all rows that can print it.
        blocks = {}
        panels = []
        for w in messages:
            legal = []
            for t,g in enumerate(w[f:]):
                deck = B.copy()
                deck.remove(B[0] if t==0 and f==1 else w[f+t-1])
                ok = {r for r in range(A+int(t==0)) if any(deck[y]==g for y in rows[r])}
                key = tuple(w[f:f+t])
                blocks[key] = ok & blocks.get(key,ok)
                legal.append(ok)
            panels.append(legal)
        if not all(blocks.values()):
            splits.append(cid)
            continue
        def can_follow(seq,m,u,v):
            # Even allow a new, unrelated bit at every read. No width larger
            # than len(seq)-1 can discard a bit before the final observation.
            def visit(t,h):
                if t==len(seq): return True
                for bit in (0,1):
                    nxt = (2*h+bit)%(2**m)
                    if (digits[t]+u*nxt+v)%A in seq[t] and visit(t+1,nxt): return True
                return False
            return visit(1,0)
        for m,u,v in product(range(1,len(digits)),range(A),range(A)):
            if all(can_follow(seq,m,u,v) for seq in panels):
                raise ValueError('incomplete certificate at cell '+str(cid))
        impossible.append(cid)
    assert len(splits)+len(impossible)==48
    return dict(split=len(splits),rest=impossible)


if __name__=='__main__':
    mask,end = map(int,sys.argv[1:])
    assert 0<mask<512 and 3<=end<99
    tic = process_time()
    print(verify(read(mask,end),end),process_time()-tic)
