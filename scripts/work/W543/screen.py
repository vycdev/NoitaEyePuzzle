"""W543 synthetic language calls. Run from repository root with python3 -B."""
import bisect
import hashlib
import itertools
import json
import math
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W517"))
import running
from model import SOURCES, LENGTHS, PALETTES

OUT = HERE.parents[2] / "results/work/W543"
LANG = ("EN", "FI")
ARMS = ("intact", "letters", "words")
FOLD = str.maketrans("ÅÄÖÈÉ", "AAOEE")


def seed(arm, case):
    key = f"W543|{arm}|{case}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), "big"))


def write(name, obj):
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    assert len(data.encode()) < 2**20
    (OUT / name).write_text(data + "\n")


class Verse:
    def __init__(self, words):
        self.words = words
        self.text = "".join(words)
        self.ends = list(itertools.accumulate(map(len, words)))
        assert self.text.isascii() and self.text.isalpha() and len(self.text) >= max(LENGTHS)

    def cut(self, start, n):
        end = start+n
        i = bisect.bisect_right(self.ends, start)
        j = bisect.bisect_left(self.ends, end)
        tokens = [self.text[max(start,self.ends[k]-len(self.words[k])):min(end,self.ends[k])]
                  for k in range(i,j+1)]
        assert all(tokens) and "".join(tokens) == self.text[start:end]
        return tokens


def load(lang):
    s = unicodedata.normalize("NFC", SOURCES[lang].read_text(encoding="utf-8-sig"))
    if lang == "EN":
        sections = re.split(r"(?m)^RUNE [IVXL]+\.[ \t]*$", s.split("\nEPILOGUE\n")[0])[1:]
        sections = [v.strip().split("\n", 1)[1] for v in sections]
    else:
        sections = re.split(r"(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$",
                            s.split("\n*** END OF THE PROJECT GUTENBERG")[0])[1:]
    assert len(sections) == 50
    return {i: Verse(re.findall(r"[^\W\d_]+", v.upper().translate(FOLD)))
            for i,v in enumerate(sections,1)}


def ranks(s):
    return bytes(ord(c)-65 for c in s)


def quads(b):
    return zip(b,b[1:],b[2:],b[3:])


def train(books):
    counts = {}
    for lang in LANG:
        tally = Counter(q for r in range(1,17) for q in quads(ranks(books[lang][r].text)))
        counts[lang] = [[*q,n] for q,n in tally.items()]
    return running.tables_for(counts)


def score(packet, judge, tables):
    terms = [running.term(q,PALETTES[judge],tables[judge])
             for body in packet for q in quads(ranks(body))]
    assert len(terms) == 1000
    return math.fsum(terms)/1000


def draw(book, lang, phase, case):
    rng = seed(phase+"-"+lang,case)
    r = rng.randint(17,25) if phase=="cal" else rng.randint(26,50)
    verse = book[r]
    starts = [rng.randrange(len(verse.text)-n+1) for n in LENGTHS]
    cuts = [verse.cut(i,n) for i,n in zip(starts,LENGTHS)]
    packet = ["".join(w) for w in cuts]
    packets = {"intact":packet}
    if phase=="test":
        for arm, lists in (("letters",map(list,packet)),("words",cuts)):
            twin = []
            for b,w in zip(packet,lists):
                rng.shuffle(w)
                twin.append("".join(w))
                assert sorted(b)==sorted(twin[-1])
            packets[arm] = twin
    return r,starts,packets


def quantile(values,p):
    x = sorted(values)
    i = p*(len(x)-1)
    j = int(i)
    return x[j]+(i-j)*(x[math.ceil(i)]-x[j])


def paired(a,b):
    wins = sum(x and not y for x,y in zip(a,b))
    losses = sum(y and not x for x,y in zip(a,b))
    n = wins+losses
    return dict(intact_only=wins, shuffle_only=losses, both=sum(a)-wins,
                neither=len(a)-sum(a)-losses,
                p=sum(math.comb(n,k) for k in range(wins,n+1))/2**n)


def holm(tests):
    prev = 0
    for i,test in enumerate(sorted(tests,key=lambda x:x["p"])):
        prev = test["adjusted"] = min(1,max(prev,test["p"]*(len(tests)-i)))


def bootstrap(rows, threshold):
    # Pre-aggregate by runo. Keep both origins and both judges paired.
    groups = {}
    for lang in LANG:
        for j in LANG:
            key = lang+"-by-"+j
            cells = [[0]*4 for _ in range(25)]
            for row in rows[lang]["test"]:
                c = cells[row["r"]-26]
                c[0] += 1
                for a,arm in enumerate(ARMS,1):
                    c[a] += row[j][arm] >= threshold[j]
            assert min(c[0] for c in cells)>0
            groups[key] = cells
    draws = {key:[[] for _ in range(5)] for key in groups}
    for i in range(10000):
        rng = seed("boot",i)
        idx = [rng.randrange(25) for _ in range(25)]
        for key,cells in groups.items():
            n,a,b,c = map(sum,zip(*(cells[k] for k in idx)))
            for sample,v in zip(draws[key],(a,b,c,a-b,a-c)):
                sample.append(v/n)
    return {k:{name:[quantile(v,.025),quantile(v,.975)]
               for name,v in zip((*ARMS,"I-L","I-W"),series)} for k,series in draws.items()}


def main():
    start = time.monotonic()
    books = {lang:load(lang) for lang in LANG}
    tables = train(books)
    rows = {lang:dict(cal=[],test=[]) for lang in LANG}
    threshold = {}
    for phase,num in (("cal",256),("test",512)):
        for lang in LANG:
            for i in range(num):
                r,starts,packets = draw(books[lang],lang,phase,i)
                row = dict(r=r,starts=starts)
                for j in LANG:
                    row[j] = {a:score(p,j,tables) for a,p in packets.items()}
                rows[lang][phase].append(row)
            if phase=="cal":
                threshold[lang] = quantile([x[lang]["intact"] for x in rows[lang][phase]],.1)
    write("packets.json",rows)
    summary = dict(threshold=threshold,contrasts={},cells={},pins={
        str(path.name):hashlib.sha256(path.read_bytes()).hexdigest() for path in
        [*SOURCES.values(),Path(running.__file__),HERE.parent/"W372/selector.py"]})
    for j in LANG:
        for lang in LANG:
            xs = rows[lang]["test"]
            calls = {a:[x[j][a]>=threshold[j] for x in xs] for a in ARMS}
            summary["cells"][lang+"-by-"+j] = {
                a:dict(count=sum(calls[a]),score=[quantile([x[j][a] for x in xs],p)
                                                 for p in (0,.1,.5,.9,1)]) for a in ARMS}
            if j!=lang:
                for a in ARMS[1:]:
                    summary["contrasts"][j+"-"+a] = paired(calls["intact"],calls[a])
    holm(list(summary["contrasts"].values()))
    summary["bootstrap"] = bootstrap(rows,threshold)
    summary["seconds"] = time.monotonic()-start
    write("screen.json",summary)
    print(summary)


if __name__=="__main__":
    main()
