"""Synthetic W578. Run from repository root with python3 -B."""
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results/work/W578"
sys.path.insert(0, str(HERE.parent/"W543"))
import screen as base
from screen import LANG, LENGTHS, PALETTES, running, quantile

ARMS = ("intact", "shuffle", "reverse")
METRICS = ("full", "join")


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f"W578|{arm}|{i}".encode()).digest(),"big"))


def write(name, obj):
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n"
    assert len(data.encode()) < 2**20
    (OUT/name).write_text(data)


def cut(verse, x, n):
    tokens = verse.cut(x,n)
    left = x>0 and x not in verse.boundaries
    right = x+n not in verse.boundaries
    return tokens, int(left), len(tokens)-right


def books_and_tables():
    books = {lang:base.load(lang) for lang in LANG}
    for book in books.values():
        for v in book.values():
            v.boundaries = set(v.ends)
    return books, base.train(books)


def sample(book, lang, phase, i, fixed=None):
    g = rng(phase+"-"+lang,i)
    r = fixed if fixed is not None else (g.randint(17,25) if phase=="cal" else g.randint(26,50))
    v = book[r]
    starts = [g.randrange(len(v.text)-n+1) for n in LENGTHS]
    return g,r,starts,[cut(v,x,n) for x,n in zip(starts,LENGTHS)]


def permute(cuts,g):
    bodies = []
    for tokens,a,b in cuts:
        part = tokens[a:b]
        if g is None:
            part.reverse()
        else:
            g.shuffle(part)
        bodies.append(tokens[:a]+part+tokens[b:])
    return bodies


def scores(bodies, lang, table):
    full, join = [], []
    for words in bodies:
        ids = [i for i,w in enumerate(words) for _ in w]
        for j,q in enumerate(base.quads(base.ranks("".join(words)))):
            val = running.term(q,PALETTES[lang],table)
            full.append(val)
            if ids[j]!=ids[j+3]:
                join.append(val)
    assert len(full)==1000 and join
    return [math.fsum(full)/1000, math.fsum(join)/len(join), len(join)]


def intervals(cells, arm="boot", reps=10000):
    # cells[runonumber-26] contains rows of binary calls or paired differences
    groups = {k:[[len(c),*map(sum,zip(*c))] for c in v] for k,v in cells.items()}
    draws = {k:[[] for _ in vs[0][1:]] for k,vs in groups.items()}
    for i in range(reps):
        g = rng(arm,i)
        idx = [g.randrange(25) for _ in range(25)]
        for k,vs in groups.items():
            n,*sums = map(sum,zip(*(vs[j] for j in idx)))
            for d,x in zip(draws[k],sums):
                d.append(x/n)
    return {k:[[quantile(d,p) for p in (.025,.975)] for d in series] for k,series in draws.items()}


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    report = {"pins":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [*base.SOURCES.values(),Path(base.__file__),Path(running.__file__),
                                HERE.parent/"W372/selector.py",HERE.parent/"W372/model.py",
                                HERE.parent/"W060/solver.py",Path(__file__).resolve()]}}
    groups,tests = {},[]
    for lang in LANG:
        rows = {}
        for phase,n in (("cal",256),("test",512)):
            rows[phase] = []
            for i in range(n):
                g,r,x,cuts = sample(books[lang],lang,phase,i)
                packets = ([w for w,a,b in cuts],permute(cuts,g),permute(cuts,None))
                vals = [scores(p,lang,tables[lang]) for p in packets]
                assert len(set(v[2] for v in vals))==1
                rows[phase].append([r,x,vals[0][2],*[v[:2] for v in vals]])
        write(lang+".json",rows)
        cutoffs = [quantile([row[3][j] for row in rows["cal"]],.1) for j in range(2)]
        rec = report[lang] = dict(cutoffs=cutoffs)
        groups[lang] = [[] for _ in range(25)]
        for phase,rr in rows.items():
            calls = [[int(v[j]>=cutoffs[j]) for v in row[3:] for j in range(2)] for row in rr]
            rec[phase] = dict(counts=list(map(sum,zip(*calls))),
                              joins=[f(row[2] for row in rr) for f in (min,max)],
                              mean_joins=sum(row[2] for row in rr)/len(rr))
            if phase=="test":
                for row,c in zip(rr,calls):
                    groups[lang][row[0]-26].append(c+[c[i]-c[i+1] for i in (0,2,4)])
                pair = base.paired([c[2] for c in calls],[c[3] for c in calls])
                tests.append(pair)
                rec["paired"] = dict() # W543 field names translated after correction
                rec["clusters"] = [[len(v),*map(sum,zip(*v))] for v in groups[lang]]
    base.holm(tests)
    for lang,test in zip(LANG,tests):
        test["full_only"] = test.pop("intact_only")
        test["join_only"] = test.pop("shuffle_only")
        report[lang]["paired"] = test
        c = report[lang]["test"]["counts"]
        report[lang]["pass"] = c[1]>=410 and c[3]<=51 and c[2]>c[3] and test["adjusted"]<=.05
        print(lang, {k:v for k,v in report[lang].items() if k!="clusters"})
    report["ci"] = intervals(groups)
    report["seconds"] = time.monotonic()-t
    write("primary.json",report)
    print(report["ci"],report["seconds"])


if __name__=="__main__":
    main()
