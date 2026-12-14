"""Write W720 full permutations for the three-location composition test."""
from inputs import (BULK, CELLS, setup, trace, eyes, book, EN, FI,
                    KEYS, alphabet, material)
import random
import sys
import hashlib

def enumerate_vectors(A):
    seen = set()
    tally = []
    digest = hashlib.sha256()
    for spread in (False,True):
        n = len(seen)
        hit = 0
        for a in range(82):
            for b in range(82):
                cols = bytes((a*(82*x//A if spread else x)+b)%82 for x in range(A))
                if len(set(cols))==A:
                    hit += 1
                    if cols not in seen:
                        digest.update(cols)
                        seen.add(cols)
        tally.append([hit,len(seen)-n])
    print(A,tally,digest.hexdigest())
    (BULK/f'columns{A}.dat').write_bytes(b''.join(sorted(seen)))

def make(kind):
    rng = random.Random(731)
    material()
    data = eyes() if kind=='eyes' else None
    books = {} if data else {l:book(l) for l in (EN,FI)}
    with (BULK/f'affine_{kind}.in').open('w') as stream:
        for i in range(0,len(CELLS),8):
            st = setup(CELLS[i])
            print(i,st.A,file=stream)
            for row in st.Q[:-1]:
                print(*row,file=stream)
            if data:
                assert st.frame==1
                alt = setup(CELLS[i+2])
                y = [trace(st,w)[49:97] for w in data]
                assert y==[trace(alt,w)[47:95] for w in data]
                assert all(len(line)==48 for line in y)
                for line in y:
                    print(*line,file=stream)
            else:
                bk = books[st.lang]
                alpha = alphabet(st,KEYS[(i//8)%8])
                for spread,a in ((0,2),(1,5)):
                    b = rng.randrange(82)
                    cols = [(a*(82*x//st.A if spread else x)+b)%82 for x in range(st.A)]
                    assert len(set(cols))==st.A
                    print(*cols,file=stream)
                    places = [0,1,2,0,1,2,0,1]
                    rng.shuffle(places)
                    digits = [rng.randrange(1,st.A if j==0 else 82) for j in places]
                    for _ in range(9):
                        j = rng.randrange(len(bk)-8)
                        x = [alpha.index(ch) for ch in bk[j:j+9]]
                        y = []
                        for p,q,place,k in zip(x,x[1:],places,digits):
                            row = (p+k)%st.A if place==0 else p
                            col = (cols[q]+k)%82 if place==1 else cols[q]
                            u = st.Q[row][col]
                            y.append((u+k)%82 if place==2 else u)
                        print(*y,file=stream)

if __name__=='__main__':
    for A in (27,30):
        enumerate_vectors(A)
    make(sys.argv[1])
