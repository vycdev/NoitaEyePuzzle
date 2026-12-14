"""Fresh directed pairs using real W718 rows and supplied phases, all literal shapes."""
from random import Random
from core import GEN, CODES, construct, variants, book, KEYWORDS, alphabet
from controls import physical
from core import check_deal, y_sd


def run():
    rng = Random(740)
    books = {n:book(n) for n in (27,30)}
    decks = check_deal()
    banks,_ = construct()
    menu = [q for idx,q,b in variants(banks)]
    with (GEN/'delays.txt').open('w') as fp:
        for i in range(256):
            v = rng.randrange(668)
            q = menu[v]
            ci = i%4
            code = CODES[ci]
            n = len(code)
            B = decks[['D9','D'][i//4%2]]
            name = alphabet(n,rng.choice(KEYWORDS))
            d = rng.randrange(1,82)
            k = [rng.randrange(82) for _ in range(137+d)]
            init = rng.sample(range(82),2)
            salts = rng.sample(range(82),2)
            print(v,[0,1,0,2][ci],d,file=fp)
            for p in (0,1):
                m = rng.randrange(96,135)
                seq = [(k[t+p*d]+salts[p])%82 for t in range(m)]
                start = rng.randrange(len(books[n])-m)
                text = [name.index(c) for c in books[n][start:start+m]]
                use_z = (i//(8<<p))%2
                wire = physical(B,q,init[p],3,seq,use_z,code,text,p)
                ys = y_sd(B,wire,3)[0]
                print(m,*ys,file=fp)


if __name__=='__main__':
    run()
