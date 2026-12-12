"""Recreate depth packets independently and use assignment bitsets for exact ranks."""
from time import perf_counter
from replay_frame import assignments,read,json,OUT,js
from test_frame import seed


class BitRanks:
    def __init__(self,f):
        groups,rows=assignments(f)
        self.within=[]
        self.between=[]
        for a,b in groups:
            self.within.append([9*i+j for i,j in a])
            self.between.append([9*i+j for i,j in b])
        self.bits=[]
        for side in (True,False):
            n=2880 if side else 362880
            vectors=[bytearray(n//8) for _ in groups]
            k=0
            for a,b,c,s in rows:
                if side and not s: continue
                q,r=divmod(k,8)
                for idx in (a,b,c):
                    vectors[idx][q]|=1<<r
                k+=1
            assert k==n
            self.bits.append([int.from_bytes(u,"little") for u in vectors])

    def flag(self,x):
        ds=[]
        for h in range(2):
            ds.append([js(x[i][h],x[j][h]) if i<j else 0 for i in range(9) for j in range(9)])
        def contrasts(a,b):
            return min(sum(map(d.__getitem__,b))/len(b)-sum(map(d.__getitem__,a))/len(a) for d in ds)
        top=max(contrasts(a,b) for a,b in zip(self.within[:3],self.between[:3]))
        if top<=1e-12: return False
        # The complement can be summed once per window and reused for all masks.
        totals=list(map(sum,ds))
        hit=[]
        for k,g in enumerate(self.within):
            for d,total in zip(ds,totals):
                same=sum(map(d.__getitem__,g))
                if (total-same)/(36-len(g))-same/len(g)<top-1e-12:
                    break
            else:
                hit.append(k)
        for bits,limit in zip(self.bits,[144,18144]):
            out=0
            for k in hit: out |= bits[k]
            if bin(out).count("1")>limit: return False
        return True


def generate(f,b,w,d,arm,j):
    rng=seed(arm,j if d is None else 3*j+d)
    labels=list(range(9)) if d is None else [x//(25,5,1)[d]%5 for x in f]
    tables={x:sorted(rng.sample(range(83),41)) for x in sorted(set(labels))}
    if arm.startswith("balance"):
        w=[[list(range(24,46)),list(range(46,73))] for _ in b]
    x=[[[],[]] for _ in b]
    for r in range(1,17):
        for i,(early,late) in enumerate(w):
            seq=b[i][:24]
            for t in range(24,late[-1]+1):
                while True:
                    k=rng.randrange(165)
                    y=k if k<83 else tables[labels[i]][(k-83)%41]
                    if y!=seq[-1]: break
                seq.append(y)
            x[i][0].extend(seq[t] for t in early)
            x[i][1].extend(seq[t] for t in late)
        if r in (1,2,4,8,16):
            yield x


if __name__=="__main__":
    start=perf_counter()
    f,b,w=read()
    engine=BitRanks(f)
    data=json.loads((OUT/"depth.json").read_text())
    out={}
    for arm in ("depth","balance"):
        for d in (0,1,2,None):
            key=arm+("null" if d is None else str(d))
            counts=[0]*5
            for j in range(256):
                for i,x in enumerate(generate(f,b,w,d,key if d is None else arm,j)):
                    counts[i]+=engine.flag(x)
            print(key,counts,flush=True)
            assert counts==[r["both"] for r in data[key][:5]]
            out[key]=counts
    out["seconds"]=perf_counter()-start
    (OUT/"check_depth.json").write_text(json.dumps(out,indent=2)+"\n")
