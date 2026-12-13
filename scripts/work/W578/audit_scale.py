"""Recompute all synthetic scale scores directly from letters."""
from audit_rank import model, ref, choose_for, json, OUT
import hashlib
import itertools
import time


def draw(pool,g):
    seq = list(pool)
    result = []
    while len(seq)>1:
        j = g(len(seq))
        result.append(seq[j])
        seq[j] = seq[-1]
        seq.pop()
    return seq+result[::-1]


def verify(book,total,lang,i,row):
    g = choose_for("scale-"+lang,i)
    r = 26+i//32
    s,ids = book[r]
    starts = [g(len(s)+1-n) for n in ref.LENS]
    assert [r,starts]==row[:2]
    internal = 0
    bags = []
    for x,n in zip(starts,ref.LENS):
        tokens = ["".join(s[k] for k in group) for _,group in
                  itertools.groupby(range(x,x+n),key=ids.__getitem__)]
        internal += sum(total(u) for u in tokens)
        left = tokens.pop(0) if x and ids[x-1]==ids[x] else ""
        right = tokens.pop() if x+n<len(s) and ids[x+n-1]==ids[x+n] else ""
        bags.append((left,tokens,right))
    orig = sum(total(s[x:x+n]) for x,n in zip(starts,ref.LENS))-internal
    signature,ranks = [],[]
    for width in range(1,5):
        pools = []
        changed = same = broken = kept = 0
        target = -internal
        for left,w,right in bags:
            chunks = [w[j:j+width] for j in range(0,len(w),width)]
            pools.append((left,["".join(v) for v in chunks],right))
            order = draw(range(len(chunks)),g)
            rearranged = [word for j in order for word in chunks[j]]
            target += total(left+"".join(rearranged)+right)
            matched = sum(x==y for x,y in zip(w,rearranged))
            same += matched
            changed += len(w)-matched
            gaps = sum(y!=x+1 for x,y in zip(order,order[1:]))
            broken += gaps
            kept += len(w)-1-gaps
        assert row[3][width-1]==[changed,same+changed,broken,broken+kept]
        refs = [sum(total(left+ref.mix(pool,g)+right) for left,pool,right in pools)-internal
                for _ in range(199)]
        signature.extend([orig,target,*refs])
        if width==1:
            baseline = refs
        for val,ys in ((orig,refs),(target,refs),(target,baseline)):
            ranks.append(200-sum(v<val for v in ys))
    assert hashlib.sha256(str(signature).encode()).hexdigest()==row[-1],(lang,i)
    assert ranks==row[2]
    return [int(v<=10) for v in ranks]


def main():
    t = time.monotonic()
    report = {}
    primary = json.loads((OUT/"scale.json").read_text())
    for lang,size in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        total = model(book,size)
        rows = json.loads((OUT/(lang+"_scale.json")).read_text())
        assert len(rows)==800
        flags = [verify(book,total,lang,i,row) for i,row in enumerate(rows)]
        counts = list(map(sum,zip(*flags)))
        assert counts==primary[lang]["counts"]
        report[lang] = dict(counts=counts,verified_distinct_trials=800*801)
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_scale.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
