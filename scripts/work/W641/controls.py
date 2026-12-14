"""Fresh input and menu reconstruction. Batch 31 shared-label control and K attribution."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import re
import time

from main import ALPHABET, books, OUT, transform, verify, render, run

MATCH = re.compile(b'[\x00-\x1d\x44-\x52]+')
assert [bool(MATCH.fullmatch(bytes([i]))) for i in range(83)] == [
    c.isalpha() or c==" " for c in ALPHABET]


def get_input():
    d = {}
    with open("data/derived/trigrams.csv") as f:
        for line in csv.DictReader(f):
            v = d.setdefault(line["message"], [])
            assert len(v)==int(line["index"])
            v.append(int(line["value"]))
    raw = [d[side+str(i)] for i in range(1,6) for side in ("east","west") if side+str(i) in d]
    chart = sorted(set(sum([p[1:] for p in raw],[])))
    return [bytes(chart.index(v) for v in p[2:]) for p in raw]


def schedules():
    seen = set()
    for words in ("CORPUS HERMETICUM|HERMETIC MUSEUM", "G R S MEAD|A E WAITE"):
        l,r = words.replace(" ","").split("|")
        for a,b in [(l,r),(r,l)]:
            for u,v in product((a,a[::-1]),(b,b[::-1])):
                for s,t in ((u,v),(u,""),("",v)):
                    for m in "XY":
                        key = s,t,m
                        if key in seen:
                            continue
                        seen.add(key)
                        f = lambda w: [ord(c)-64 for c in w]*135 if w else [0]*135
                        yield key, (list(zip(f(s),f(t)))[:135], m=="X")


def decode(y, schedule):
    taps, use_x = schedule
    x = bytearray(len(y))
    prior = x if use_x else y
    for i, c in enumerate(y):
        a,b = taps[i]
        x[i]=(c-a*(prior[i-2] if i>1 else 66)-b*(prior[i-1] if i else 66))%83
    return bytes(x)


def scores(pack, specs):
    for spec in specs:
        yield max(len(word) for y in pack for word in MATCH.findall(decode(y,spec)))


def control(actual, arm, n):
    rng = random.Random(int(sha256(f"W641|{arm}|{n}".encode()).hexdigest(),16))
    if arm=="R":
        order = list(range(83))
        order.remove(66)
        rng.shuffle(order)
        order.insert(66,66)
        return [p.translate(bytes(order)+bytes(173)) for p in actual]
    result = []
    for y in actual:
        while True:
            row = bytearray(y)
            for i in reversed(range(1,len(row))):
                j = rng.randrange(i+1)
                row[i],row[j] = row[j],row[i]
            if not any(a==b for a,b in zip(row,b'B'+row)):
                result.append(bytes(row))
                break
    return result


def strength(actual, keys, specs):
    result = {}
    for lang, runos in books():
        for i,k in enumerate(keys[:32]):
            if not all(k[:2]):
                continue
            starts, losses, ties, wrong, complete, missing = [],0,0,[],0,[]
            for first in range(50):
                packet = []
                for j,y in enumerate(actual):
                    s = runos[(first+j)%50]
                    for pos in range(len(s)-len(y)+1):
                        x = [ALPHABET.index(c) for c in s[pos:pos+len(y)]]
                        wire = transform(x,k,False)[0]
                        if all(a!=b for a,b in zip([66]+wire,wire)):
                            assert verify(wire,k)==x
                            packet.append(bytes(wire))
                            starts.append(pos)
                            break
                    else:
                        missing.append([first,j])
                if len(packet)!=9:
                    continue
                complete+=1
                values = list(scores(packet,specs))
                for idx,spec in enumerate(specs):
                    assert values[idx]==max(run(decode(y,spec)) for y in packet)
                correct = values.pop(i)
                assert correct==135
                wrong.append(max(values))
                ties+=max(values)==correct
                losses+=max(values)>correct
            result[f"{lang}{i}"]=dict(complete=complete,missing=missing,ties=ties,
                    losses=losses,wrong=wrong,max_start=max(starts))
    return result


def main():
    start = time.monotonic()
    actual = get_input()
    primary = json.loads((OUT/"primary.json").read_text())
    keys,specs = zip(*schedules())
    assert len(specs)==64
    for k,spec,d in zip(keys,specs,primary["arms"]):
        assert list(k)==d["key"]
        rows = [decode(y,spec) for y in actual]
        assert [max(map(len,MATCH.findall(row))) for row in rows]==d["scores"]
        assert sha256("\n".join(map(render,rows)).encode()).hexdigest()==d["sha256"]
    for i,values in enumerate(primary["nulls"],1):
        assert list(scores(control(actual,"N",i), specs))==values
    maxima,high = [],0
    for i in range(1,1000):
        packet = control(actual,"R",i)
        values = list(scores(packet,specs))
        maxima.append(max(values))
        if maxima[-1]>high:
            high = maxima[-1]
            j = values.index(high)
            top = i,j
            lines = [render(verify(list(y),keys[j])) for y in packet]
            assert max(run(decode(y,specs[j])) for y in packet)==high
            assert lines==[render(decode(y,specs[j])) for y in packet]
    print(top, Counter(maxima),sum(z>=17 for z in maxima), *lines, sep="\n",flush=True)
    stats = strength(actual,keys,specs)
    print(sum(r['complete'] for r in stats.values()),max(max(r['wrong']) for r in stats.values()))
    report = dict(R=maxima,top=top,plants=stats,seconds=time.monotonic()-start)
    (OUT/"controls.json").write_text(json.dumps(report)+"\n")
    print(report["seconds"])


if __name__=="__main__":
    main()
