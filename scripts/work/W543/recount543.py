"""Independent parsing, sample reconstruction, scores and direct extrema."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

DIR = Path("results/work/W543")
LENS = (98,102,117,101,136,123,118,119,113)
FILES = dict(EN="english_pg5186", FI="finnish_pg7000")


def parse(lang):
    path = Path("data/reference_texts/kalevala_"+FILES[lang]+".txt")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    sections = {}
    skip = False
    for line in lines:
        if line == "EPILOGUE" or line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        if skip:
            assert line.strip()
            skip = False
            continue
        if ((lang=="EN" and line.startswith("RUNE ") and line.rstrip().endswith(".")
             and len(line.split())==2) or
            (lang=="FI" and line.startswith("  ") and line.strip().endswith(" runo")
             and len(line.split())==2)):
            sections[len(sections)+1] = []
            skip = lang=="EN"
        elif sections:
            sections[len(sections)].append(line)
    assert len(sections)==50
    result = {}
    for r,verse in sections.items():
        word = -1
        new = True
        chars,ids = [],[]
        for c in unicodedata.normalize("NFC","\n".join(verse)).upper():
            if c.isalpha():
                word += new
                new = False
                chars.append(unicodedata.normalize("NFD",c)[0])
                ids.append(word)
            else:
                new = True
        result[r] = ("".join(chars),ids)
    return result


class Model:
    def __init__(self, corpus, k):
        words = Counter()
        tri = Counter()
        for r in range(1,17):
            s = corpus[r][0]
            for i in range(3,len(s)):
                tri[s[i-3:i]] += 1
                words[s[i-3:i+1]] += 1
        self.cost = {q: math.log1p(v)-math.log(k+tri[q[:3]]) for q,v in words.items()}
        self.back = {q:-math.log(k+n) for q,n in tri.items()}
        self.deflt = -math.log(k)

    def series(self,s):
        return [self.cost.get(s[i-3:i+1],self.back.get(s[i-3:i],self.deflt))
                for i in range(3,len(s))]

    def score(self,bodies):
        return sum(sum(self.series(b)) for b in bodies)/1000


def stream(arm,i):
    g = random.Random(int(hashlib.sha256(("W543|%s|%d"%(arm,i)).encode()).hexdigest(),16))
    def choose(n):
        while True:
            x = g.getrandbits(n.bit_length())
            if x<n:
                return x
    return choose


def mix(seq,choose):
    pool = list(seq)
    out = []
    while len(pool)>1:
        i = choose(len(pool))
        out.append(pool[i])
        pool[i] = pool[-1]
        pool.pop()
    return "".join(pool+out[::-1])


def reconstruct(book,arm,i,test,row):
    choice = stream(arm,i)
    r = 26+choice(25) if test else 17+choice(9)
    s,ids = book[r]
    starts = [choice(len(s)+1-n) for n in LENS]
    assert (r,starts)==(row["r"],row["starts"])
    plain = [s[x:x+n] for x,n in zip(starts,LENS)]
    yield "intact",plain
    if test:
        yield "letters",[mix(b,choice) for b in plain]
        twin = []
        for x,n in zip(starts,LENS):
            chunks = {}
            for k in range(x,x+n):
                chunks[ids[k]] = chunks.get(ids[k],"")+s[k]
            twin.append(mix(chunks.values(),choice))
        yield "words",twin


def main():
    start = time.monotonic()
    report = json.loads((DIR/"screen.json").read_text())
    rows = json.loads((DIR/"packets.json").read_text())
    books = {k:parse(k) for k in FILES}
    models = {k:Model(books[k],v) for k,v in [("EN",26),("FI",29)]}
    check = {}
    diff,total = 0,0
    for src,book in books.items():
        for phase in ("cal","test"):
            for i,row in enumerate(rows[src][phase]):
                for a,p in reconstruct(book,phase+"-"+src,i,phase=="test",row):
                    for j,m in models.items():
                        val = m.score(p)
                        diff = max(diff,abs(val-row[j][a]))
                        total += 1
                        check.setdefault((src,phase,a,j),[]).append(val)
    assert diff<1e-10
    for j in models:
        cut = sum(sorted(check[j,"cal","intact",j])[25:27])/2
        assert abs(cut-report["threshold"][j])<1e-10
        for src in books:
            for a in ("intact","letters","words"):
                calls = [x>=cut for x in check[src,"test",a,j]]
                assert calls==[x[j][a]>=report["threshold"][j] for x in rows[src]["test"]]
                assert sum(calls)==report["cells"][src+"-by-"+j][a]["count"]
    receipt = dict(scores=total,max_error=diff,seconds=time.monotonic()-start)
    print(receipt)
    (DIR/"replay.json").write_text(json.dumps(receipt)+"\n")


if __name__=="__main__":
    main()
