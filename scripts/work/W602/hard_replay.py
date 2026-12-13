from hard import candidates,plant_hard
from common import *
from time import perf_counter

def read(name):return json.loads((OUT/(name+'.json')).read_text())

def run():
    start=perf_counter()
    head,eye,_=eyes()
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    pools=[candidates(b,d[3]) for b,d in zip(books,base)]
    meta=read('hard_plants')
    packets=[eye]
    for i in range(24):
        rand=rng('hard',i)
        h=i%2
        pos,neg,coll,info=zip(*(plant_hard(books[h],p,z,head,rand) for p,z in zip(pools[h],eye)))
        assert list(info)==meta[i]
        packets.extend([pos,neg,coll])
    lib=c.CDLL(str(TMP/'replay.dylib'))
    lib.init.restype=lib.check.restype=None
    n=len(packets)
    lib.init(ints(W),n,b''.join(z for panel in zip(*packets) for z in panel))
    observed=read('hard_observed')
    rows=[]
    availability=[]
    for r in range(-1,199):
        rand=rng('sameLength',r)
        row=[[] for _ in packets]
        av=[]
        for h,b in enumerate(books):
            tags=[[],[]]
            for run in b.runs:
                order=list(range(len(run)))
                if r>=0:
                    same={}
                    for ix,w in enumerate(run):same.setdefault(len(w),[]).append(ix)
                    for width in sorted(same):
                        orig=same[width]
                        copy=orig[:]
                        rand.shuffle(copy)
                        for i,j in zip(orig,reversed(copy)):order[i]=j
                for i in order:
                    tags[0].append(run[i])
                    tags[1].append(tuple(sorted(run[i])))
            assert list(map(len,tags[0]))==b.lengths
            count=ints([0]*(n*18))
            summary=ints([0]*36)
            lib.check(len(b.ends),ints(b.ends),ints(b.lengths),*map(lambda t:ints(ids(t)),tags),count,summary)
            assert summary[:9]==summary[9:18]==base[h][0]
            av.append(summary[18:])
            for k in range(n*2):
                vec=count[9*k:9*(k+1)]
                if r<0:assert vec==observed[k//2][2*h+k%2]
                row[k//2].append([9-vec.count(0),sum(vec)])
        availability.append(av)
        if r>=0:rows.extend(row)
        if r%25==0:print(r,perf_counter()-start,flush=True)
    ref=read('hard')
    assert availability==ref['availability'] and rows==read('hard_words')
    # Every packet is assessed against matched N only for the histogram-
    # preserving pair. A pure converse collision is a local check only.
    ntable=read("N")[::49]
    for q,record in enumerate(ref['data']):
        if q and q%3==0:continue
        for t,(scores,nums,call) in enumerate(record):
            vec=observed[q][t]
            assert scores==[9-vec.count(0),sum(vec)]
            assert nums==[1+sum(line[t][1]>=sum(vec) for line in table) for table in (ntable,rows[q::n])]
            ordered=sorted(max(item[1]) for item in record)
            rank=ordered.index(max(nums))
            holm=all(v*(4-i)<=10 for i,v in enumerate(ordered[:rank+1]))
            assert call==bool(all(vec) and holm)
    save('hard_replay.json',dict(seconds=perf_counter()-start,checked_cells=len(rows)*4))
if __name__=='__main__':run()
