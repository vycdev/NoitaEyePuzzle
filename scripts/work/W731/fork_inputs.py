"""W731 affine follow-up 5. All raw y[25:37] identically framed after reset."""
from inputs import (CELLS, BULK, setup, trace, eyes, book, EN, FI,
                    KEYS, alphabet, material, base, w721lib)
import random
import sys


def make(kind):
    rng = random.Random(731)
    material()
    data = eyes() if kind=='eyes' else None
    books = {} if data else {l:book(l) for l in (EN,FI)}
    with (BULK/f'fork_{kind}.in').open('w') as stream:
        for i in range(0,len(CELLS),8):
            st = setup(CELLS[i])
            print(i,st.A,file=stream)
            for row in st.Q[:-1]:
                print(*row,file=stream)
            if data:
                assert st.frame==1
                alt = setup(CELLS[i+2])
                for s in (st,alt):
                    assert len({tuple(trace(s,w)[:25-s.frame]) for w in data[:3]})==1
                y = [trace(st,w)[24:36] for w in data]
                assert y==[trace(alt,w)[22:34] for w in data]
                for line in y:
                    print(*line,file=stream)
            else:
                bk = books[st.lang]
                alpha = alphabet(st,KEYS[(i//8)%8])
                for spread,a in ((0,6),(1,7)):
                    b = rng.randrange(82)
                    cols = [(a*(82*x//st.A if spread else x)+b)%82 for x in range(st.A)]
                    assert len(set(cols))==st.A
                    print(*cols,file=stream)
                    places = []
                    for _ in range(3):
                        group=[0,1,2]*4
                        rng.shuffle(group)
                        places.extend(group)
                    tape = [rng.randrange(1,st.A if j==0 else 82) for j in places]
                    for panel in range(9):
                        j = rng.randrange(len(bk)-35)
                        x = [alpha.index(ch) for ch in bk[j:j+36]]
                        if panel==0:
                            prefix=x[:24]
                        if panel in (1,2):
                            x[:24]=prefix
                        y = []
                        for t,(q,place,k) in enumerate(zip(x,places,tape)):
                            row = (x[t-1]+k*(place==0)) % st.A if t else st.A
                            col = (cols[q]+k*(place==1))%82
                            y.append((st.Q[row][col]+k*(place==2))%82)
                        wire = w721lib.enc_sd(st.B,y,1,[base.C0[panel]])
                        assert trace(st,wire)==y
                        if panel==0:
                            head=wire[1:25]
                        if panel in (1,2):
                            assert wire[1:25]==head
                        print(*y[24:],file=stream)

if __name__=='__main__':
    make(sys.argv[1])
