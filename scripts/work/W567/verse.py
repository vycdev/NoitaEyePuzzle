"""Supplied-key packet sensitivity and no-double conditioning, synthetic only."""
from hashlib import sha256
from itertools import product
import json
import sys
from pathlib import Path
from random import Random
from time import monotonic
import unicodedata

from screen import (OUT, MENU, KEYS, LENGTHS, ALPHABET, sources, transform, replay,
                    legal, menu)
from census import WORDS, SIZE, path, direct
from letters import ALLOWED, compare

LOWER = "--lower" in sys.argv
PALETTE = ALLOWED if LOWER else range(30)

LENS = [n-1 for n in LENGTHS]


def texts(language):
    if language == "EN":
        name = "english_pg5186"
        starts = [1238,1516,1950,2645,3272,3559,3831,4260,4570,5195,5787]
        skip = 2
    else:
        name = "finnish_pg7000"
        starts = [95,447,831,1418,1943,2190,2430,2804,3092,3684,4200]
        skip = 1
    s = Path("data/reference_texts/kalevala_"+name+".txt").read_text()
    lines = unicodedata.normalize("NFC",s).upper().splitlines()
    chunks = [[ALPHABET.find(c) for c in ''.join(lines[a-1+skip:b-1]) if c.isalpha()]
              for a,b in zip(starts,starts[1:])]
    assert chunks[0] == sources()[int(language=="FI")]
    return chunks


def prefix_counts(src,keys,sign):
    counts = [0]*len(LENS)
    for i in range(len(src)-134):
        p = src[i:i+135]
        w = transform(p,keys,sign,False)
        v,_ = replay(p,keys,sign)
        assert v == w
        first = next((t for t in range(135) if w[t]==(w[t-1] if t else 66)),135)
        assert legal(v[:first]) and (first==135 or not legal(v[:first+1]))
        for j,n in enumerate(LENS):
            counts[j] += int(n<=first)
    return dict(total=len(src)-134, legal=counts)


def packet(chunks,keys,sign):
    book = start = 0
    positions, wires = [], []
    for n in LENS:
        while book < len(chunks):
            if start+n > len(chunks[book]):
                book += 1
                start = 0
                continue
            p = chunks[book][start:start+n]
            if -1 in p:  # Skip windows containing any unrepresentable letter.
                start += 1
                continue
            w = transform(p,keys,sign,False)
            if legal(w):
                assert replay(p,keys,sign)[0] == w and transform(w,keys,sign,True) == p
                wires.append(w)
                positions.append([book+1,start])
                start += n
                break
            start += 1
        else:
            raise ValueError("Insufficient legal samples")
    return wires,positions


def exact(w):
    hits = set()
    for order,sign in MENU:
        slots = list(path(w,order))
        axes = []
        for j,axis in enumerate(WORDS):
            checks = [(r,x) for k,r,x in slots if k==j]
            opts = [key for key in axis if all((x-sign*(ord(key[r])-65))%83 in PALETTE
                                                for r,x in checks)]
            axes.append(opts)
        hits.update(product(*axes))
    assert KEYS in hits
    return hits


def tie(w,words):
    for order,sign in MENU:
        if all((x-sign*(ord(words[j][r])-65))%83 in PALETTE for j,r,x in path(w,order)):
            return True
    return False


def assess(wires,tag):
    assert max(map(max,direct(wires,KEYS,PALETTE)))==135
    hits = exact(wires[4])
    result = dict(exact_count=len(hits),exact_tail=len(hits)/SIZE)
    for arm in ("N1","keys"):
        count = 0
        for i in range(199):
            rng = Random(int.from_bytes(sha256(f"W567|plant-{tag}-{arm}|{i}".encode()).digest(),"big"))
            if arm=="N1":
                packet = []
                for wire in wires:
                    v = wire.copy()
                    while True:
                        rng.shuffle(v)
                        if legal(v):
                            break
                    packet.append(v)
                words = KEYS
            else:
                packet = wires
                words = tuple(''.join(rng.sample(k,len(k))) for k in KEYS)
            ok = tie(packet[4],words)
            if arm=="keys":
                assert ok == (words in hits)
            if i==0:
                table = compare(packet,words)[0] if LOWER else menu(packet,words)[1]
                assert ok == (max(map(max,table))==135)
            count += int(ok)
        result[arm] = count
    a,b = sorted((result["N1"],result["keys"]))
    result["both"] = a<=4 and b<=9
    return result


def main():
    start = monotonic()
    report = {}
    for language in ("EN","FI"):
        chunks = texts(language)
        for i,(order,sign) in enumerate(MENU):
            keys = [KEYS[j] for j in order]
            tag = f"{language}-{i}"
            counts = prefix_counts(chunks[0],keys,sign)
            wires,positions = packet(chunks,keys,sign)
            result = assess(wires,tag)
            report[tag] = dict(counts=counts,positions=positions,**result)
            print(tag,counts["legal"][4],positions[-1],result,flush=True)
    (OUT/("lower_verse.json" if LOWER else "verse.json")).write_text(json.dumps(report)+"\n")
    print(monotonic()-start)


if __name__=="__main__":
    main()
