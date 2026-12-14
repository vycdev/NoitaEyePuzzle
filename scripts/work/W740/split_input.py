"""Phase and stream inputs and supplied-rank controls for split.cpp."""
from core import GEN, KEYWORDS, CODES, STOPS, P, G
from screen import shifts
from random import Random


def run():
    rng = Random(740)
    with (GEN/'phases.bin').open('wb') as fp:
        for w in KEYWORDS:
            for i in range(len(w)):
                fp.write(shifts(w[i:]+w[:i],134,0))
        for d in STOPS:
            for seed in STOPS[d]:
                for t in range(85):
                    fp.write(shifts(chr(82),134,seed*pow(G,t,P)%P))
    with (GEN/'residuals.bin').open('wb') as fp:
        for i in range(384):
            c = i%4
            code = CODES[c]
            w = rng.choice(KEYWORDS)
            a,b = rng.sample(range(len(w)),2)
            u,v = rng.sample(range(85),2)
            start = rng.choice(STOPS[rng.choice(['D9','D'])])
            x = shifts(w[a:]+w[:a],134,start*pow(G,u,P)%P)
            y = shifts(w[b:]+w[:b],134,start*pow(G,v,P)%P)
            p,q = rng.sample(range(82),2)
            left = [(x[t]+p+rng.choice(code))%82 for t in range(134)]
            right = [(y[t]+q+rng.choice(code))%82 for t in range(121)]
            for pair in [False,True]:
                vals = [(left[t]-x[t]-(right[t]-y[t] if pair else 0))%82
                        for t in range(121 if pair else 134)]
                fp.write(bytes(([0,1,0,2][c],pair)))
                fp.write(bytes(vals))
                rng.shuffle(vals)
                fp.write(bytes(range(82))+bytes(len(vals)-82))


if __name__=='__main__':
    run()
