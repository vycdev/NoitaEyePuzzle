"""W641. Run from repository root with python3 -B."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

sys.path[:0] = ["scripts", "scripts/work/W060"]
import corpus
from solver import ALPHABET

OUT = Path("results/work/W641")
TMP = Path("generated/work_W641")
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
KEYS = [("CORPUSHERMETICUM", "HERMETICMUSEUM"), ("GRSMEAD", "AEWAITE")]
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
GOOD = [c.isalpha() or c == " " for c in ALPHABET]


def eyes():
    rows = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    with open("data/derived/trigrams.csv") as f:
        csv_rows = list(csv.reader(f))[1:]
    rebuilt, framed = [], []
    for name in corpus.NAMES:
        body = rows[name]
        grid = body["rows"]
        assert corpus.triangles(grid) == body["trigrams"]
        assert [(g["row"], g["col"], g["orientation"]) for g in body["glyphs"]] == [
            (i, j, v) for i, line in enumerate(grid) for j, v in enumerate(line)]
        vals = []
        for r in range(0, len(grid), 2):
            a, b = grid[r:r+2]
            # Each adjacent pair contributes three columns to each physical row.
            assert (len(a)+len(b)) % 3 == 0
            for i in range((len(a)+len(b))//3):
                j = i//2*3
                ds = [b[j+2], b[j+1], a[j+2]] if i%2 else [a[j], a[j+1], b[j]]
                digits = "".join(map(str, ds))
                v = int(digits, 5)
                rebuilt.append([name, str(len(vals)), str(r//2), ("up","down")[i%2], digits, str(v)])
                vals.append(v)
        assert vals == body["values"] and vals[1] == 66
        framed.append(vals)
    assert rebuilt == csv_rows
    chart = sorted({v for row in framed for v in row[1:]})
    assert chart == list(range(83))
    return framed, chart, [[chart.index(v) for v in row[2:]] for row in framed]


def books():
    # W372 via W214 source.load_books boundaries.
    for lang, file in [("EN","english_pg5186"), ("FI","finnish_pg7000")]:
        s = Path(f"data/reference_texts/kalevala_{file}.txt").read_text(encoding="utf-8-sig")
        if lang == "EN":
            sections = re.split(r"(?m)^RUNE [IVXL]+\.[ \t]*$", s.split("\nEPILOGUE\n")[0])[1:]
            sections = [v.lstrip().split("\n", 1)[1] for v in sections]
        else:
            sections = re.split(r"(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$",
                                s.split("\n*** END OF THE PROJECT GUTENBERG")[0])[1:]
        assert len(sections) == 50
        yield lang, [" ".join(re.findall("[A-Z]+" if lang=="EN" else "[A-ZÅÄÖ]+",
                                         unicodedata.normalize("NFC", v).upper())) for v in sections]


def menu():
    seen = {}
    for family, pair in zip("TA", KEYS):
        for swap, a, b, use, mode in itertools.product(range(2), (1,-1), (1,-1), ("B","U","V"), "XY"):
            u, v = pair[::(-1 if swap else 1)]
            k = (u[::a] if use!="V" else "", v[::b] if use!="U" else "", mode)
            seen.setdefault(k, []).append(f"{family}{swap}{'+' if a==1 else '-'}{'+' if b==1 else '-'}{use}{mode}")
    assert len(seen)==64 and sum(map(len,seen.values()))==96
    return seen


def coeff(k, n):
    return [(ord(s[i%len(s)])-64 if s else 0, ord(t[i%len(t)])-64 if t else 0)
            for s,t in [k[:2]] for i in range(n)]


def transform(row, k, inverse):
    p = q = 66
    out, states = [], []
    for w, (u,v) in zip(row, coeff(k,len(row))):
        states.append((p,q))
        z = (w + (-1 if inverse else 1)*(p*u+q*v)) % 83
        out.append(z)
        p,q = q, (z if inverse == (k[2]=="X") else w)
    return out, states


def independent(src, k, inverse):
    # Triangular substitution using absolute indices. In the nonrecursive
    # direction the history is exactly the source.
    u,v,m = k
    sign = -1 if inverse else 1
    rec = (m=="X" and inverse) or (m=="Y" and not inverse)
    a,b = [[ALPHABET.index(c)+1 for c in word] or [0] for word in (u,v)]
    A = (a*(1+len(src)//len(a)))[:len(src)]
    B = (b*(1+len(src)//len(b)))[:len(src)]
    dest = [66,66]
    hist = dest if rec else [66,66]+src
    for i, val in enumerate(src):
        dest.append((val + sign*(A[i]*hist[i]+B[i]*hist[i+1])) % 83)
    # First four without modular reduction of the intermediate terms.
    d0 = src[0] + sign*66*(A[0]+B[0])
    h0 = d0 if rec else src[0]
    d1 = src[1] + sign*(66*A[1]+h0*B[1])
    h1 = d1 if rec else src[1]
    d2 = src[2] + sign*(h0*A[2]+h1*B[2])
    h2 = d2 if rec else src[2]
    d3 = src[3] + sign*(h1*A[3]+h2*B[3])
    assert [z%83 for z in (d0,d1,d2,d3)] == dest[2:6]
    return dest[2:], list(zip(hist[:-2],hist[1:-1]))


def verify(y,k):
    x,h = transform(y,k,True)
    assert (x,h) == independent(y,k,True)
    assert (y,h) == independent(x,k,False) == transform(x,k,False)
    return x


def plant(k, samples):
    changes = []
    for x in samples:
        y,_ = transform(x,k,False)
        assert verify(y,k)==x
        j = len(y)//2
        y[j] = (y[j]+1)%83
        other = verify(y,k)
        assert x[:j]==other[:j] and x[j]!=other[j]
        changes.append(sum(a!=b for a,b in zip(x,other)))
    return changes


def draw(rows, i):
    seed = int.from_bytes(hashlib.sha256(f"W641|N|{i}".encode()).digest(),"big")
    rng = random.Random(seed)
    packet = []
    for row in rows:
        while True:
            new = row.copy()
            rng.shuffle(new)
            if all(x!=y for x,y in zip([66]+new,new)):
                packet.append(new)
                break
    return packet


def run(x):
    best = current = 0
    for r in x:
        current = current+1 if GOOD[r] else 0
        if current>best:
            best=current
    return best


def render(x):
    return "".join(ALPHABET[r] for r in x)


def audit(packet,k):
    rows = [verify(y,k) for y in packet]
    scores = list(map(run,rows))
    lines = list(map(render,rows))
    assert scores == [max(map(len, re.split(r"[^a-zA-ZÅÄÖ ]", line))) for line in lines]
    return scores, lines


def main():
    start = time.monotonic()
    framed, chart, actual = eyes()
    lengths = list(map(len,actual))
    samples = [list(range(83))]+[[ALPHABET.index(c) for c in s[:n]]
        for _,book in books() for s,n in zip(book,lengths)]
    trials = menu()
    receipt = {"lengths":lengths,"heads":[r[:2] for r in framed],"alphabet":ALPHABET,"arms":[]}
    display = []
    for i,(k,labels) in enumerate(trials.items()):
        changed = plant(k,samples)
        scores, lines = audit(actual,k)
        for line,row in zip(lines,framed):
            y,_ = independent([ALPHABET.index(c) for c in line], k, False)
            assert row[:2]+[chart[j] for j in y]==row
        receipt["arms"].append(dict(id=i,labels=labels,key=k,scores=scores,damage=changed,
            sha256=hashlib.sha256("\n".join(lines).encode()).hexdigest()))
        display.append(f"{i} {labels[0]}\n"+"\n".join(lines))
    assert len(set(d["sha256"] for d in receipt["arms"]))==64
    nulls, best = [], -1
    for i in range(1,200):
        packet = draw(actual,i)
        scores = []
        for j,k in enumerate(trials):
            panel, lines = audit(packet,k)
            scores.append(max(panel))
            if scores[-1]>best:
                best = scores[-1]
                strongest = f"N{i} arm{j}\n"+"\n".join(lines)
                receipt["top_null"] = [i,j,best]
        nulls.append(scores)
    receipt["nulls"] = nulls
    high = max(max(row["scores"]) for row in receipt["arms"])
    receipt["score"] = high
    receipt["tail"] = (1+sum(max(r)>=high for r in nulls))/200
    bulk = TMP/"read.txt"
    bulk.write_text("\n".join(display+[strongest])+"\n")
    receipt["bulk"] = [bulk.stat().st_size, hashlib.sha256(bulk.read_bytes()).hexdigest()]
    receipt["seconds"] = time.monotonic()-start
    (OUT/"primary.json").write_text(json.dumps(receipt,ensure_ascii=False)+"\n")
    print({k:v for k,v in receipt.items() if k not in ("arms","nulls")})


if __name__=="__main__":
    main()
