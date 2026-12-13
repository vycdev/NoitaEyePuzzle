"""Reconstruct cyclic relabellings and score full strings minus word interiors."""
import hashlib
import time
from audit_contrast import bags, judge, ref, OUT, json, choose_for
from audit_rank import model
from audit_train import reorder


def cycles(p):
    seen = set()
    sizes = []
    for i in range(len(p)):
        if i not in seen:
            k = 0
            while i not in seen:
                k += 1
                seen.add(i)
                i = p[i]
            sizes.append(k)
    return sorted(sizes)


def verify(book,lang,i,total,standard,contrast,row):
    g = choose_for("mask-"+lang,i)
    bodies = bags(book,26+i//32,g)
    tokens = [s for left,w,right in bodies for s in [left,*w,right] if s]
    inner = sum(total(w) for w in tokens)
    n = 1000-sum(max(0,len(w)-3) for w in tokens)
    inside = sum(sum(standard.series(w)) for w in tokens)
    buckets = []
    for l,w,r in bodies:
        buckets.append([[j for j,s in enumerate(w) if len(s)==size]
                        for size in sorted(set(map(len,w)))])

    def draw():
        orders = []
        for sets in buckets:
            d = {}
            for indices in sets:
                d.update(zip(indices,reorder(indices,g)))
            orders.append([d[j] for j in range(len(d))])
        return orders

    masked = draw()
    conjugated = []
    for p in masked:
        moved = [j for j in range(len(p)) if p[j]!=j]
        rename = list(range(len(p)))
        for j,k in zip(moved,reorder(moved,g)):
            rename[j] = k
        inverse = [rename.index(j) for j in range(len(p))]
        q = [rename[p[j]] for j in inverse]
        assert cycles(p)==cycles(q)
        assert [j for j,k in enumerate(q) if j!=k]==moved
        conjugated.append(q)
    identity = [list(range(len(w))) for l,w,r in bodies]

    def render(orders):
        return [l+"".join(w[j] for j in p)+r for (l,w,r),p in zip(bodies,orders)]

    for sequences,stats in zip((masked,conjugated),row[2]):
        counts = [0]*6
        for (_,w,_),p in zip(bodies,sequences):
            z = [w[j] for j in p]
            counts[0] += len(p)
            counts[1] += len(p)-sum(j==k for j,k in enumerate(p))
            counts[2] += sum(a!=b for a,b in zip(w,z))
            counts[3] += sum(len(a)!=len(b) for a,b in zip(w,z))
            counts[4] += len(p)-1
            counts[5] += len(p)-1-sum(p[j]+1==p[j+1] for j in range(len(p)-1))
        assert stats==counts
    packets = list(map(render,(identity,masked,conjugated)))
    _,gap = contrast(bodies)
    vals = [(sum(sum(standard.series(b)) for b in packet)-inside)/n for packet in packets]
    vals += list(map(gap,packets))
    values = [sum(map(total,packet))-inner for packet in packets]
    values += [sum(map(total,render(draw())))-inner for _ in range(199)]
    assert hashlib.sha256(str(values).encode()).hexdigest()==row[3]
    assert [200-sum(v>y for y in values[3:]) for v in values[:3]]==row[1]
    return vals


def main():
    t = time.monotonic()
    report = {}
    primary = json.loads((OUT/"mask.json").read_text())
    for lang,k in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        total = model(book,k)
        standard = ref.Model(book,k)
        contrast = judge(book,lang,k)
        rows = json.loads((OUT/(lang+"_mask.json")).read_text())
        cuts = primary[lang]["thresholds"]
        delta = 0
        calls = []
        assert len(rows)==800
        for i,row in enumerate(rows):
            vals = verify(book,lang,i,total,standard,contrast,row)
            delta = max(delta,max(abs(a-b) for a,b in zip(vals,row[0])))
            calls.append([int(x>=cuts[j//3]) for j,x in enumerate(vals)]+[int(r<=10) for r in row[1]])
        counts = list(map(sum,zip(*calls)))
        assert counts==primary[lang]["counts"] and delta<1e-10
        report[lang] = dict(counts=counts,max_error=delta,integer_scores=len(rows)*202)
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_mask.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
