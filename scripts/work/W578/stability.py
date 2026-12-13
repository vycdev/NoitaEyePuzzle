"""Simultaneous fixed-model calibration probability bounds."""
from bisect import bisect_right
import math
import time
from joins import LANG, books_and_tables, rng, LENGTHS, cut, permute, write
from train578 import training
from contrast578 import judge

N = 32768
E = math.sqrt(math.log(12000)/(2*N))


def prob(p, first, last):
    return math.fsum(math.comb(256,j)*p**j*(1-p)**(256-j) for j in range(first,last+1))


def bounds(cal,intact,uniform):
    result = {}
    for kind,err in (("inner",E),("outer",-E)):
        i = math.ceil(N*(.90+err))
        j = math.ceil(N*(.20-err))
        assert i-1<N*(.90+err)<i and j-1<N*(.20-err)<j
        lo,hi = uniform[i-1],intact[j-1]
        a,b = bisect_right(cal,lo),bisect_right(cal,hi)
        x,y = max(0,min(1,a/N+err)),max(0,min(1,b/N-err))
        if hi<=lo:
            bound = 0
        elif kind=="inner":
            bound = max(0,1-prob(x,26,256)-prob(y,0,26))
        else:
            bound = min(prob(x,0,26),prob(y,26,256),1)
        result[kind] = dict(lo=lo,hi=hi,cal_counts=[a,b],bound=bound)
    assert result["inner"]["bound"]<=result["outer"]["bound"]+1e-12
    return result


def main():
    t = time.monotonic()
    books,pool = books_and_tables()
    _,pos,neg = training(books,pool)
    report = dict(epsilon=E,n=N)
    for lang in LANG:
        score = judge(lang,pos,neg)
        cal,intact,uniform = [],[],[]
        for phase in ("stabilitycal","stabilitytest"):
            for i in range(N):
                g = rng(phase+"-"+lang,i)
                iscal = phase=="stabilitycal"
                v = books[lang][g.randint(17,25) if iscal else g.randint(26,50)]
                cuts = [cut(v,g.randrange(len(v.text)-n+1),n) for n in LENGTHS]
                (cal if iscal else intact).append(score([w for w,a,b in cuts]))
                if not iscal:
                    uniform.append(score(permute(cuts,g)))
        report[lang] = bounds(sorted(cal),sorted(intact),sorted(uniform))
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    write("stability.json",report)


if __name__=="__main__":
    main()
