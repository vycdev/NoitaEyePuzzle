"""Concentrate on the two forks. Strip the common history down to the
equalities it actually forces. No gate or text recovery on the test packet."""
from inputs import (CELLS, BULK, setup, trace, eyes, write_case, book, EN, FI,
                    base, KEYS, alphabet)
import random
from contextlib import ExitStack
import sys

def double_wire(st, seq, k, shift, head):
    wire = list(head)
    for t,x in enumerate(seq):
        r = (seq[t-1]+k[t])%st.A if t else st.A
        z = (st.Q[r][st.C[x]]+shift[t])%82
        prev = wire[-1] if len(wire)>1 else st.B[0]
        wire.append([i for i in st.B if i!=prev][z])
    return wire

def make(kind):
    rng = random.Random(731)
    data = eyes() if kind=='eyes' else None
    books = {} if data else {l:book(l) for l in (EN,FI)}
    with ExitStack() as stack:
        stream=stack.enter_context((BULK/f'dual_{kind}.in').open('w'))
        if not data:
            states=stack.enter_context((BULK/'dual_states.in').open('w'))
        for i,cell in enumerate(CELLS):
            if i%4: # raw y and table identical from c21 in the two frames / modes
                continue
            if data is None and i not in (0,28,52,72):
                continue
            st = setup(cell)
            if data:
                assert st.frame==1
                alt = setup(CELLS[i+2])
                y = [trace(st,w)[20:69] for w in data]
                assert y==[trace(alt,w)[18:67] for w in data]
                for triple,n in [(data[:3],24),(data[6:],20)]:
                    for m in (st,alt):
                        assert len({tuple(trace(m,w)[:n+1-m.frame]) for w in triple})==1
            else:
                bk = books[st.lang]
                alpha = alphabet(st,KEYS[i//4%8])
                X = []
                for b in range(9):
                    j = rng.randrange(len(bk)-69)
                    X.append([alpha.index(x) for x in bk[j:j+69]])
                for b in [1,2]:
                    X[b][:24]=X[0][:24]
                for b in [7,8]:
                    X[b][:20]=X[6][:20]
                k = [rng.randrange(st.A) for _ in range(69)]
                s = [rng.randrange(82) for _ in range(69)]
                assert sum(bool(a*b) for a,b in zip(k[20:],s[20:]))>=35
                wires = [double_wire(st,x,k,s,[base.C0[j]]) for j,x in enumerate(X)]
                y = [trace(st,w)[20:] for w in wires]
                print(i,file=states)
                for t in range(19,69):
                    print(*(x[t] for x in X),file=states)
            assert y[0][:4]==y[1][:4]==y[2][:4]
            write_case(stream,i,st,y)

if __name__=='__main__':
    make(sys.argv[1])
