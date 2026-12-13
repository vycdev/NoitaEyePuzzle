"""Forward enumeration only. Independent CSV framing and shuffles."""
import csv
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time
import unicodedata

OUT = Path("results/work/W582")
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "".join(chr(i) for i in range(33,127)
                                              if not chr(i).isupper())
A = A[:83]
KEYS = [(18,1),(16,0),(8,11),(11,0)]


def books(lang, sep=""):
    en = lang=="EN"
    name = "english_pg5186" if en else "finnish_pg7000"
    text = Path("data/reference_texts/kalevala_"+name+".txt").read_text(encoding="utf-8-sig")
    if en:
        chunks = re.split(r"(?m)^RUNE [IVXL]+\.[ \t]*$", text.split("\nEPILOGUE\n")[0])[1:]
        chunks = [c.lstrip().split("\n",1)[1] for c in chunks]
    else:
        chunks = re.split(r"(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$",
                          text.split("\n*** END OF THE PROJECT GUTENBERG")[0])[1:]
    assert len(chunks)==50
    for c in chunks:
        words = re.findall(r"[^\W\d_]+",unicodedata.normalize("NFC",c).upper())
        yield [A.find(v) for v in sep.join(words)]


def inputs():
    rows = {}
    with open("data/derived/trigrams.csv") as f:
        for x in csv.DictReader(f):
            rows.setdefault(x["message"],[]).append(int(x["digits_base5"],5))
    assert len(rows)==9 and all(row[1]==66 for row in rows.values())
    return [v[2:] for v in rows.values()]


def make(o,sw):
    coeff = [KEYS[ord(c)-65][::1-2*sw] for c in o]
    def plus(u,v,j):
        a,b = coeff[j]
        return (u+pow(v+a,2,83)+b)%83
    inv,fw = {},{}
    for x,y in itertools.product(range(83),repeat=2):
        u = plus(x,y,0)
        v = plus(y,u,1)
        w = plus(u,v,2)
        z = plus(v,w,3)
        inv[w,z] = (x,y)
        fw[x,y] = (w,z)
    assert len(inv)==len(fw)==6889
    return inv,fw


def apply(row,s,mapping,step=-65):
    result = row[:s]
    for pair in zip(row[s::2],row[1+s::2]):
        result.extend(mapping[pair])
    if (len(row)-s)%2:
        result.append((row[-1]+step)%83)
    return result


def runs(rows,lower=True):
    best = 0
    for row in rows:
        n = 0
        for v in row:
            n = n+1 if v<30 or (lower and v>=68) else 0
            best = max(best,n)
    return best


def rng(tag,i):
    return random.Random(int(hashlib.sha256(f"W582|{tag}|{i}".encode()).hexdigest(),16))


def legal(row):
    return all(a!=b for a,b in zip([66]+row,row))


def main():
    start = time.perf_counter()
    orig = json.loads((OUT/"trial.json").read_text())
    eyes = inputs()
    tables = {(o,b):make(o,b) for o in orig["actual"] for b in (0,1)}
    audit = {}
    for (o,b),(inv,_) in tables.items():
        for s in (0,1):
            rows = [apply(row,s,inv) for row in eyes]
            record = orig["actual"][o][2*b+s]
            rendered = "\n".join("".join(A[i] for i in row) for row in rows)
            assert hashlib.sha256(rendered.encode()).hexdigest()==record["sha256"]
            assert [runs([row]) for row in rows]==record["panels"]
            assert runs(rows)==record["score"]
            counts = Counter(itertools.chain(*rows))
            outside = sum(n for v,n in counts.most_common()[30:])
            audit[o+str(b)+str(s)] = [runs(rows),runs(rows,False),len(counts),outside]
    guide = [v for k,v in audit.items() if k.startswith("ABCD")]
    print(guide,min(x[3] for x in audit.values()),min(x[2] for x in audit.values()))
    nulls = {}
    for tag,h in [("N1",0),("prefix",23)]:
        scores = []
        for i in range(1,200):
            r = rng(tag,i)
            packet = []
            for row in eyes:
                while True:
                    z = row[h:]
                    r.shuffle(z)
                    if legal(row[:h]+z):
                        packet.append(row[:h]+z)
                        break
            menu = [[apply(x,s,tables["ABCD",b][0]) for x in packet]
                    for b,s in itertools.product(range(2),repeat=2)]
            if h==0:
                assert [runs(q) for q in menu]==orig["N1"][i-1]
            scores.append([max(runs(q,flag) for q in menu) for flag in [True,False]])
        nulls[tag] = scores
        print(tag,[1+sum(row[j]>=max(q[j] for q in guide) for row in scores) for j in [0,1]])
    controls = {}
    for lang in ("EN","FI"):
        src = list(books(lang))
        for b,s in itertools.product(range(2),repeat=2):
            tag = f"K-{lang}-{b}-{s}"
            outcomes = []
            for i in range(1,25):
                r = rng(tag,i)
                ws = []
                for text,row in zip(src,eyes):
                    n = len(row)
                    while True:
                        j = r.randrange(len(text)-n+1)
                        p = text[j:j+n]
                        if -1 in p: continue
                        w = apply(p,s,tables["ABCD",b][1],65)
                        if legal(w):
                            assert apply(w,s,tables["ABCD",b][0])==p
                            ws.append(w)
                            break
                wrong = max(runs([apply(x,t,inv) for x in ws])
                            for (o,f),(inv,_) in tables.items() if o!="ABCD" for t in (0,1))
                assert max(len(row) for row in ws)==135
                outcomes.append(wrong)
            controls[tag] = outcomes
            print(tag,max(outcomes))
    result = dict(audit=audit,nulls=nulls,wrong=controls,seconds=time.perf_counter()-start)
    print(result["seconds"])
    (OUT/"audit.json").write_text(json.dumps(result,indent=1)+"\n")


if __name__=="__main__":
    main()
