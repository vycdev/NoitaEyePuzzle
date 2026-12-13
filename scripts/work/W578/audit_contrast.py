"""Full-minus-internal score replay with shuffled-count subtraction."""
from functools import lru_cache
import math
import time
from audit_train import words, subtract, reorder
from replay578 import choose_for, ref, OUT, json


def judge(book,lang,k):
    (pos,ph),(neg,nh) = subtract(book,lang,k)
    fallback = -math.log(k)

    @lru_cache(maxsize=400000)
    def cost(q):
        return pos.get(q,ph.get(q[:3],fallback))-neg.get(q,nh.get(q[:3],fallback))

    def summed(s):
        return sum(cost(s[i:i+4]) for i in range(len(s)-3))

    def measure(bodies,perms=None):
        tokens = [s for left,w,right in bodies for s in [left,*w,right] if s]
        internal = sum(summed(s) for s in tokens)
        n = 1000-sum(max(0,len(s)-3) for s in tokens)
        def score(texts):
            return (sum(summed(s) for s in texts)-internal)/n
        orig = score(left+"".join(w)+right for left,w,right in bodies)
        if perms is not None:
            return orig,score(l+"".join(w[j] for j in p)+r for (l,w,r),p in zip(bodies,perms))
        return orig,score
    return measure


def bags(book,r,g):
    s,ids = book[r]
    result = []
    for n in ref.LENS:
        j = g(len(s)+1-n)
        w = words(s[j:j+n],ids[j:j+n])
        l = w.pop(0) if j and ids[j-1]==ids[j] else ""
        u = w.pop() if j+n<len(s) and ids[j+n]==ids[j+n-1] else ""
        result.append((l,w,u))
    return result


def main():
    t = time.monotonic()
    report = {}
    primary = json.loads((OUT/"contrast.json").read_text())
    for lang,k in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        measure = judge(book,lang,k)
        cut = primary[lang]["cut"]
        calls = json.loads((OUT/(lang+"_contrast.json")).read_text())
        assert len(calls["flags"])==12800
        per = [[0]*4 for _ in range(25)]
        for i,expected in enumerate(calls["flags"]):
            g = choose_for("contrast-"+lang,i)
            v = bags(book,26+i//512,g)
            orig,score = measure(v)
            y = score(l+ref.mix(w,g)+u for l,w,u in v)
            z = score(l+"".join(reversed(w))+u for l,w,u in v)
            pairs = score(l+ref.mix(["".join(w[j:j+2]) for j in range(0,len(w),2)],g)+u
                          for l,w,u in v)
            flags = [x>=cut for x in (orig,y,z,pairs)]
            assert sum(2**j*b for j,b in enumerate(flags))==int(expected,16)
            for j,b in enumerate(flags):
                per[i//512][j] += b
        assert per==primary[lang]["clusters"]
        assert list(map(sum,zip(*per)))==primary[lang]["counts"]
        rows = json.loads((OUT/(lang+"_witness.json")).read_text())
        extra = json.loads((OUT/(lang+"_extra.json")).read_text())
        delta = 0
        pairs = [0]*4
        for i,row in enumerate(rows):
            perms = (row or extra[str(i)])[0]
            g = choose_for("test-"+lang,i)
            v = bags(book,26+g(25),g)
            a,b = measure(v,perms)
            x,y = calls["transfer"][i]
            delta = max(delta,abs(x-a),abs(y-b))
            pairs[2*(a>=cut)+(b>=cut)] += 1
            assert (b>a)==(y>x)
        assert delta<1e-10 and pairs==primary[lang]["transfer"]
        report[lang] = dict(calls=12800*4,paired=pairs,max_transfer_error=delta)
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_contrast.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
