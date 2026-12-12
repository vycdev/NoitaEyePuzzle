"""Run from repository root with python3 -B scripts/work/W567/screen.py."""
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

sys.path.insert(0, str(Path("scripts").resolve()))
from corpus import NAMES, triangles
from work.W060.solver import ALPHABET, HEAD, LENGTHS

OUT = Path("results/work/W567")
KEYS = ("JAUHO", "SUOLA", "RAHA")
MENU = list(itertools.product(itertools.permutations(range(3)), (1, -1)))


def load():
    js = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    with open("data/derived/trigrams.csv") as f:
        rows = list(csv.DictReader(f))
    panels = []
    for name, length in zip(NAMES, LENGTHS):
        m = js[name]
        assert triangles(m["rows"]) == m["trigrams"]
        stream = []
        # Reconstruct each CSV triangle by its linear position within the pair.
        for pair, (a, b) in enumerate(zip(m["rows"][::2], m["rows"][1::2])):
            assert (len(a)+len(b)) % 3 == 0
            for j in range((len(a)+len(b))//3):
                x = 3*(j//2)
                ds = [b[x+2], b[x+1], a[x+2]] if j%2 else [a[x], a[x+1], b[x]]
                digits = "".join(map(str, ds))
                value = int(digits, 5)
                r = rows.pop(0)
                assert list(r.values()) == [name, str(len(stream)), str(pair),
                                             ("up","down")[j%2], digits, str(value)]
                stream.append(value)
        assert stream == m["values"] and len(stream) == length+1 and stream[1] == 66
        panels.append(stream)
    assert not rows
    chart = sorted({v for panel in panels for v in panel[1:]})
    assert len(chart) == len(ALPHABET) == 83 and chart[66] == 66
    wires = [[chart.index(v) for v in panel[2:]] for panel in panels]
    assert all(legal(w) for w in wires)
    return panels, chart, wires


def legal(w):
    return all(a != b for a,b in zip([66]+w, w))


def transform(data, keys, sign, decrypt):
    prev, pos, out = 66, [0]*3, []
    for v in data:
        i = prev % 3
        shift = ALPHABET.index(keys[i][pos[i]])*sign
        out.append((v-shift if decrypt else v+shift) % 83)
        prev = v if decrypt else out[-1]
        pos[i] += 1
        if pos[i] == len(keys[i]):
            pos[i] = 0
            k = (i+1)%3
            pos[k] = (pos[k]+1)%len(keys[k])
    return out


def replay(plain, keys, sign):
    # Independent forward route. Total turns include passive increments.
    direct, overflow, passive = [0]*3, [0]*3, [0]*3
    wire = [66]
    for p in plain:
        i = wire[-1] % 3
        n = len(keys[i])
        before = direct[i]+overflow[i-1]
        letter = keys[i][before % n]
        wire.append((p+sign*(ord(letter)-65)) % 83)
        direct[i] += 1
        wraps = (before+1)//n-passive[i]
        if wraps > overflow[i]:
            j = (i+1)%3
            if (direct[j]+wraps)%len(keys[j]) == 0:
                passive[j] += 1
            overflow[i] = wraps
    return wire[1:], passive


def sources():
    def read(name):
        s = Path("data/reference_texts/kalevala_"+name+".txt").read_text()
        return unicodedata.normalize("NFC", s).upper().splitlines()
    fi, en = read("finnish_pg7000"), read("english_pg5186")
    assert "KYMMENES RUNO" in fi[3683]
    assert all(k+"MYLLYN" in line for k,line in zip(KEYS, fi[4099:4102]))
    return [[ALPHABET.index(c) for c in "".join(lines) if c.isalpha()]
            for lines in (en[1241:1515], fi[97:446])]


def checks():
    samples = sources()
    results = []
    for perm, sign in MENU:
        keys = [KEYS[j] for j in perm]
        starts = []
        for sample in samples + [list(range(83))*2]:
            size = 96 if sample in samples else 83
            for start in range(len(sample)-size+1):
                p = sample[start:start+size]
                w = transform(p, keys, sign, False)
                if legal(w):
                    break
            else:
                raise ValueError("No legal plant")
            assert replay(p,keys,sign)[0] == w and transform(w,keys,sign,True) == p
            bad = w.copy()
            bad[37] = next(x for x in range(83) if x not in w[36:39])
            q = transform(bad,keys,sign,True)
            assert q[:37] == p[:37] and q[37] != p[37] and replay(p,keys,sign)[0] != bad
            starts.append(start)
        results.append(starts)
    return results


def score(p):
    best = run = 0
    for x in p:
        run = run+1 if x < len(HEAD) else 0
        if run > best:
            best = run
    assert best == max(map(len, re.findall('[A-ZÅÄÖ ]+', ''.join(ALPHABET[x] for x in p))),default=0)
    return best


def menu(wires, words, raw=None):
    outputs, scores, passive = [], [], []
    for perm,sign in MENU:
        keys = [words[j] for j in perm]
        packet, row, count = [], [], 0
        for i,w in enumerate(wires):
            p = transform(w,keys,sign,True)
            v,skip = replay(p,keys,sign)
            assert v == w
            if raw:
                panels,chart = raw
                assert [panels[i][0],66]+[chart[x] for x in v] == panels[i]
            count += sum(skip)
            packet.append(''.join(ALPHABET[x] for x in p))
            row.append(score(p))
        outputs.append(packet)
        scores.append(row)
        passive.append(count)
    return outputs,scores,passive


def draw(arm,i,wires):
    seed = hashlib.sha256(f"W567|{arm}|{i}".encode()).digest()
    rng = random.Random(int.from_bytes(seed,"big"))
    if arm == "keys":
        return wires, [''.join(rng.sample(k,len(k))) for k in KEYS]
    packet = []
    for w in wires:
        v = w.copy()
        while True:
            rng.shuffle(v)
            if legal(v):
                break
        assert sorted(v) == sorted(w)
        packet.append(v)
    return packet, KEYS


def show(label, packet):
    print(label)
    for name,s in zip(NAMES,packet):
        print(name+'|'+s+'|')


def main():
    start = time.monotonic()
    record = dict(plant_starts=checks(), menu=MENU)
    panels,chart,wires = load()
    outputs, scores, passive = menu(wires,KEYS,(panels,chart))
    assert len(set(map(tuple,outputs))) == 12
    actual = max(map(max,scores))
    record.update(scores=scores, passive=passive, chart=chart, maximum=actual)
    for i,packet in enumerate(outputs):
        show(i,packet)
    for arm in ("N1","keys"):
        maxima = []
        for i in range(199):
            w,words = draw(arm,i,wires)
            packets,rows,_ = menu(w,words)
            values = list(map(max,rows))
            if not maxima or max(values) > max(maxima):
                idx = values.index(max(values))
                winner = (i,idx,words)
                top = packets[idx]
            maxima.append(max(values))
        hits = sum(v >= actual for v in maxima)
        record[arm] = dict(maxima=maxima,winner=winner,hits=hits,p=(hits+1)/200)
        show((arm,winner),top)
        print(arm,hits,max(maxima))
    print(actual,scores,passive,time.monotonic()-start)
    (OUT/"screen.json").write_text(json.dumps(record,indent=2)+"\n")


if __name__ == "__main__":
    main()
