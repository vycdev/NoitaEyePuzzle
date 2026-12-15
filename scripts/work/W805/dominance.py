"""A lower bound for all monotone rules that keep any length-eight Eye run."""
from common import *
from ctypes import CDLL, POINTER, c_int, c_char_p, create_string_buffer
from time import perf_counter

native=CDLL(str(TMP/"dominance.dylib")).lower
native.argtypes=[c_char_p,c_int,c_char_p,c_int,c_char_p,POINTER(c_int),c_int,c_int,c_char_p]
native.restype=None
ZERO=(0,)*9


def vectors(rows,hits,tx=None):
    vals={}
    coverage=Counter()
    for p,a,q,b,n,r in hits:
        xy=list(zip(rows[p][a-1:a+n-1],rows[q][b-1:b+n-1]))
        repeat=sum(k>=2 for k in Counter(xy).values())
        diff=sum(x!=y for x,y in xy)
        for i in range(n):
            key=p,a+i,q,b+i
            coverage[key]+=1
            if 4<=i<n-4:
                left,right=set(xy[:i]),set(xy[i+1:])
                vals[key]=(n,r,repeat,diff,i,n-i-1,len(left&right),int(xy[i] in left),int(xy[i] in right))
    v=[]
    wrong=[]
    runs=[]
    for run in I.runs({e for e in vals if coverage[e]==1}):
        p,a,q,b,n=run
        if n<8:
            continue
        runs.append((len(v),run))
        for i in range(n):
            v.append(vals[p,a+i,q,b+i])
            if tx:
                wrong.append(int(tx[p][a+i-1]!=tx[q][b+i-1]))
        v.append(ZERO)
        wrong.append(0)
    return v,bytes(wrong),runs


def alt_vectors(rows,hits,tx=None):
    s,veto=hit_data(rows,hits)
    edges=long_edges(s.keys()-veto)
    feats={}
    for p,a,q,b,n,r in hits:
        u=rows[p][a-1:a+n-1]
        y=rows[q][b-1:b+n-1]
        counts=Counter(u)
        base=(n,len(u)-len(counts),sum(c>1 for c in counts.values()),n-sum(l==r for l,r in zip(u,y)))
        for j,g in enumerate(u):
            e=p,a+j,q,b+j
            if e in edges:
                assert e not in feats
                feats[e]=base+(j,n-1-j,s[e],int(u.index(g)<j),int(g in u[j+1:]))
    v=[]
    wrong=[]
    for p,a,q,b,n in I.runs(edges):
        for j in range(n):
            v.append(feats[p,a+j,q,b+j])
            if tx:
                wrong.append(int(tx[p][a+j-1]!=tx[q][b+j-1]))
        v.append(ZERO)
        wrong.append(0)
    return v,bytes(wrong)


def encode_features(v):
    return b"".join(bytes(t) for t in v)


class Blocks:
    def __init__(self):
        rows=[bytes(r[1:]) for r in I.E]
        hits=scan(rows)
        v,_,runs=vectors(rows,hits)
        assert v==alt_vectors(rows,hits)[0]
        self.vec=v
        self.raw=encode_features(v)
        self.runs=runs
        self.blocks=[]
        pairs=[]
        for start,(p,a,q,b,n) in runs:
            for j in range(n-7):
                for size in range(8,n-j+1):
                    self.blocks.append((p,a+j,q,b+j,size))
                    pairs.extend((start+j,start+j+size))
        self.bounds=(c_int*len(pairs))(*pairs)
        self.maximum=max(w[-1] for w in self.blocks)

    def evaluate(self,v,wrong,dim):
        out=create_string_buffer(len(self.blocks))
        native(self.raw,len(self.vec),encode_features(v),len(v),wrong,self.bounds,len(out),dim,out)
        return out.raw

    def independent(self,vec,wrong,dim):
        # One bit per practice cell. A zero separator interrupts each run.
        # Build masks meeting each threshold, then intersect coordinates.
        if not any(wrong):
            # Also check clean packet output, unless there are no features.
            if not vec:
                return bytes(len(self.blocks))
        masks=[]
        for col in zip(*vec):
            high=max(col)
            layers=[0]*(high+2)
            for i,val in enumerate(col):
                layers[val]|=1<<i
            for j in range(high-1,-1,-1):
                layers[j]|=layers[j+1]
            masks.append(layers)
        cover=[]
        for cell in self.vec:
            c=(1<<len(vec))-1
            for k,th in enumerate(cell[:dim]):
                if th>=len(masks[k]):
                    c=0
                    break
                c &= masks[k][th]
            cover.append(c)
        any_error=[0]
        raw=sum(w<<i for i,w in enumerate(wrong))
        for _ in range(self.maximum):
            any_error.append(raw|(any_error[-1]>>1))
        out=bytearray()
        for start,run in self.runs:
            n=run[-1]
            for j in range(n-7):
                eligible=0
                for size in range(1,n-j+1):
                    eligible |= cover[start+j+size-1]
                    if size<8:
                        continue
                    steps=1
                    starts=eligible
                    while steps<size and starts:
                        jump=min(steps,size-steps)
                        starts &= starts>>jump
                        steps+=jump
                    out.append(int(bool(starts))+int(bool(starts&any_error[size])))
        return bytes(out)


def test(index,lang,law):
    t0=perf_counter()
    stats={k:[[0,0] for _ in index.blocks] for k in (7,9)}
    for i in range(2000):
        texts,key,*_=sample(lang,law,i,"dominance")
        tx=texts[0]
        rows=encode(law,key,tx,i<25)
        hits=scan(rows)
        vec,w,runs=vectors(rows,hits,tx)
        assert (vec,w)==alt_vectors(rows,hits,tx)
        for dim in stats:
            status=index.evaluate(vec,w,dim)
            assert status==index.independent(vec,w,dim)
            for x,row in zip(status,stats[dim]):
                row[0]+=int(x>0)
                row[1]+=int(x==2)
    result={}
    for d,s in stats.items():
        minimum=min(x[1] for x in s)
        ids=[i for i,x in enumerate(s) if x[1]==minimum]
        best=min(range(len(s)),key=lambda i:s[i][1]/s[i][0] if s[i][0] else 2)
        result[d]=dict(minimum=minimum,minimum_indices=ids,lowest_fraction_index=best,counts=s)
        print(lang,law,d,minimum,len(ids),index.blocks[ids[0]],s[best],flush=True)
    return dict(seconds=round(perf_counter()-t0,3),tables=result)


if __name__=="__main__":
    start=perf_counter()
    index=Blocks()
    print(len(index.blocks),index.runs,flush=True)
    data={lang+"-"+law:test(index,lang,law) for lang,law in CELLS}
    save("dominance.json",dict(blocks=index.blocks,cases=data,seconds=round(perf_counter()-start,3)))
