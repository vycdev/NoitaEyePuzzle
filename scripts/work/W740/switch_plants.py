"""Known bilingual inputs with independent changes to table and input directions."""
from core import GEN, CODES, KEYWORDS, alphabet, book, check_deal, inverse, y_sd
from random import Random


def run():
    rng = Random(740)
    books = {n:book(n) for n in (27,30)}
    decks = check_deal()
    raw = (GEN/'address.bin').read_bytes()
    with (GEN/'switch.bin').open('wb') as fp:
        for i in range(128):
            v = rng.randrange(662)
            B = decks[rng.choice(['D9','D'])]
            n = (27,30)[i%2]
            alpha = alphabet(n,rng.choice(KEYWORDS))
            pos = v*2*82**2
            q = tuple(raw[pos+j*82:pos+j*82+82] for j in range(82))
            directions = (q,q[::-1],inverse(q),inverse(q)[::-1])
            program = [(rng.randrange(4),rng.randrange(2),rng.randrange(82),
                        CODES[(n==30)*2+rng.randrange(2)]) for _ in range(134)]
            init = rng.randrange(82)
            fp.write(v.to_bytes(2,'little'))
            for p,l in enumerate([99,103,118,102,137,124,119,120,114]):
                start = rng.randrange(len(books[n])-l)
                physical = [B[74+p],66,5]
                for t,ch in enumerate(books[n][start:start+l-3]):
                    direction,fb,k,c = program[t]
                    row = init if not t else (z if fb else y)
                    z = (c[alpha.index(ch)]+k)%82
                    y = directions[direction][row][z]
                    fresh = B.copy()
                    fresh.remove(physical[-1])
                    physical.append(fresh[y])
                fp.write(bytes(y_sd(B,physical,3)[0]))


if __name__=='__main__':
    run()
