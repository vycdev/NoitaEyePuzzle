"""Descriptive return times under each distinct oriented move and a fresh unrelated move."""
import time
from collections import Counter
import model as m


def main():
    tic = time.monotonic()
    cells = {}
    for label,b,S,f in m.CELLS:
        if f == 1:
            cells.setdefault(tuple(S),label[:-3])
    cells[None] = "unrelated"
    data = []
    ncheck = 0
    for tup,label in cells.items():
        for lang,(text,letters) in m.W.TEXT.items():
            A = len(letters)
            for activity in (.5,1.):
                for k in range(1,5):
                    rand = m.rng("X4", label, lang, activity,k)
                    h = Counter()
                    for i in range(2000):
                        a,b = m.V.make_pair(rand,text,k)
                        if tup is None:
                            while True:
                                S = rand.sample(m.I,83)
                                if sum(len(c)//2 for c in m.cycles(S)) >= A:
                                    break
                            bank = m.Banks(S,A)
                        else:
                            S = list(tup)
                            bank = m.banks(tup,A)
                        key,swaps = m.legal(rand,A,S,activity,bank)
                        x,lx = m.V.encode("NC50",key,a,m.I,m.I,{})
                        y,ly = m.V.encode("NC50",key,b,m.I,m.I,{})
                        assert x[:20]==y[:20] and x[20]!=y[20]
                        assert not m.V.has_double(x) and not m.V.has_double(y)
                        diff = [u!=v for u,v in zip(x[20:],y[20:])]
                        r = m.V.xq(diff,4) or 41
                        assert r == next((j for j in range(1,41) if x[20+j:24+j]==y[20+j:24+j]),41)
                        if i%100==0:
                            for t,g,last in [(a,x,lx),(b,y,ly)]:
                                assert m.physical(t,m.I,S,key["slots"],swaps)==(g,last)
                            ncheck+=1
                        h[r]+=1
                    order = sorted(h.elements())
                    data.append([label,lang,activity,k,(order[999]+order[1000])/2,
                                 sum(h[j] for j in range(1,5)),h[41]]+[h[j] for j in range(1,41)])
        print(label, round(time.monotonic()-tic,3),flush=True)
    m.table("forks.tsv",["move","lang","activity","k","median","le4","censored"]+
            [str(i) for i in range(1,41)],data)
    print("pairs",2000*len(data),"physical checks",ncheck)


if __name__=="__main__":
    main()
