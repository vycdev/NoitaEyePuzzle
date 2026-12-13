"""One fixed split can rule out all global thresholds under the draw law."""
import math
import time
import hashlib
from joins import books_and_tables, sample, permute, scores, write
from replay578 import ref, choose_for, rearrange

N = 16384
SPLIT = -2.476


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    corpus = ref.parse("FI")
    model = ref.Model(corpus,29)
    counts = [[0]*4 for _ in range(25)]
    error = 0
    digest = hashlib.sha256()
    for i in range(N):
        g,r,x,cuts = sample(books["FI"],"FI","proof",i)
        packets = ([w for w,a,b in cuts],permute(cuts,g),permute(cuts,None))
        choose = choose_for("proof-FI",i)
        assert r==26+choose(25)
        s,ids = corpus[r]
        assert x==[choose(len(s)+1-n) for n in ref.LENS]
        tokens,shuf,rev = zip(*(rearrange(s,ids,j,n,choose) for j,n in zip(x,ref.LENS)))
        internal = [v for w in tokens for u in w for v in model.series(u)]
        c = counts[r-26]
        c[0] += 1
        for a,(p,check) in enumerate(zip(packets,([s[j:j+n] for j,n in zip(x,ref.LENS)],shuf,rev)),1):
            assert list(check)==["".join(w) for w in p]
            _,j,n = scores(p,"FI",tables["FI"])
            assert n==1000-len(internal)
            y = (sum(sum(model.series(b)) for b in check)-sum(internal))/n
            error = max(error,abs(j-y))
            assert (j>=SPLIT)==(y>=SPLIT)
            c[a] += j>=SPLIT
            digest.update(bytes((r,a,j>=SPLIT)))
    assert error<1e-10
    total = list(map(sum,zip(*counts)))
    eps = math.sqrt(math.log(3000)/(2*N))
    bounds = [total[1]/N+eps,total[2]/N-eps,total[3]/N-eps]
    print(total,bounds,error)
    write("proof.json",dict(split=SPLIT,counts=counts,total=total,bounds=bounds,
                            margin=eps,max_error=error,sha256=digest.hexdigest(),
                            seconds=time.monotonic()-t))


if __name__=="__main__":
    main()
