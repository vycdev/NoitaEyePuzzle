"""Find (never exclude) word permutations dominating their intact bags."""
import json
import time
from joins import LANG, OUT, sample, books_and_tables, write, rng, scores
from rank578 import scorer


def improve(cut,g,score):
    words,a,b = cut
    w = words[a:b]
    n = len(w)
    forbidden = set(zip(w,w[1:]))

    def value(p):
        z = [w[j] for j in p]
        if any(pair in forbidden for pair in zip(z,z[1:])):
            return None
        if sum(x==y for x,y in zip(w,z))*5>n:
            return None
        return score([words[:a]+z+words[b:]])

    best = None
    for _ in range(512):
        p = list(range(n))
        g.shuffle(p)
        v = value(p)
        if v is not None and (best is None or v>best):
            best,winner = v,p
    if best is None:
        return None
    for _ in range(4):
        old = best
        p = winner.copy()
        for i in range(n):
            for j in range(i+1,n):
                p[i],p[j] = p[j],p[i]
                v = value(p)
                if v is not None and v>best:
                    best,winner = v,p.copy()
                p[i],p[j] = p[j],p[i]
        if best==old:
            break
    return winner


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    report = {}
    for lang in LANG:
        score = scorer(lang,tables[lang])
        raw = json.loads((OUT/(lang+".json")).read_text())["test"]
        rows = []
        missing = 0
        for i,(r,x,n,original,*_) in enumerate(raw):
            _,k,starts,cuts = sample(books[lang],lang,"test",i)
            assert k==r and x==starts
            g = rng("witness-"+lang,i)
            perms = [improve(c,g,score) for c in cuts]
            missing += perms.count(None)
            if None in perms:
                rows.append(None)
                continue
            before = [w for w,a,b in cuts]
            after = [w[:a]+[w[a+j] for j in p]+w[b:] for (w,a,b),p in zip(cuts,perms)]
            full,join,count = scores(after,lang,tables[lang])
            assert n==count
            rows.append([perms,score(after)-score(before),join-original[1],full-original[0]])
        good = [row for row in rows if row and min(row[1:])>0]
        report[lang] = dict(missing_bodies=missing,complete=512-rows.count(None),
                            wins=len(good),minimum_gain=min((v[2] for v in good),default=None))
        write(lang+"_witness.json",rows)
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    write("witness.json",report)


if __name__=="__main__":
    main()
