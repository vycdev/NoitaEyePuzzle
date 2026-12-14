"""Supplied pre-deal rows, physically encrypt bilingual panels with the nine clock laws."""
from random import Random
from core import (GEN,CODES,construct,variants,book,KEYWORDS,alphabet,check_deal,y_sd)


def run():
    rng = Random(740)
    books = {n:book(n) for n in (27,30)}
    decks = check_deal()
    banks,_ = construct()
    menu = [q for idx,q,b in variants(banks)]
    with (GEN/'feedback.txt').open('w') as fp:
        for i in range(144):
            v = rng.randrange(668)
            q = menu[v]
            ci,h = i//9%4,i%9
            code = CODES[ci]
            n = len(code)
            B = decks[['D9','D'][i//36%2]]
            name = alphabet(n,rng.choice(KEYWORDS))
            k = [rng.randrange(82) for _ in range(137)]
            init = rng.randrange(82)
            print(v,[3,1,0,2][ci],h,file=fp)
            for p,l in enumerate([99,103,118,102,137,124,119,120,114]):
                start = rng.randrange(len(books[n])-l)
                prev = 5
                msg = [B[74+p],66,5]
                for t,ch in enumerate(books[n][start:start+l-3]):
                    if t==0:
                        row = init
                    else:
                        row = [y+k[t-1],z+k[t-1],y-k[t-1],z-k[t-1],
                               y+k[t],z+k[t],y-k[t],z-k[t],j][h]%82
                    j = name.index(ch)
                    z = (code[j]+k[t])%82
                    y = q[row][z]
                    fresh = B.copy()
                    fresh.remove(prev)
                    prev = fresh[y]
                    msg.append(prev)
                print(l,*y_sd(B,msg,3)[0],file=fp)


if __name__=='__main__':
    run()
