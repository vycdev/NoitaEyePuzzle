"""Outer bounds only. No key inference or candidate texts."""
import json
from itertools import permutations, groupby
from time import monotonic
from screen import OUT, KEYS, HEAD, ALPHABET, load, transform

PUNCT = HEAD + """.,:;!?"'-()"""
SETS = {"HEAD": HEAD, "punctuated": PUNCT,
        "mixed": PUNCT + ''.join(c for c in ALPHABET if c.islower())}
SIGNS = {"+": (1,), "-": (-1,), "either": (1,-1)}


def support(chars, word, signs):
    forward = {(ALPHABET.index(p)+s*ALPHABET.index(k))%83
               for p in chars for s in signs for k in word}
    inverse = {x for x in range(83)
               if any(ALPHABET[(x-s*(ord(k)-65))%83] in chars
                      for k in word for s in signs)}
    assert forward == inverse
    return forward


def stats(bits):
    return [bits.count(False),max((sum(g) for k,g in groupby(bits) if k),default=0)]


def bounds(wires, chars, signs):
    broad = support(chars,''.join(KEYS),signs)
    loose = [stats([x in broad for x in w]) for w in wires]
    routed = []
    for order in permutations(KEYS):
        images = [support(chars,k,signs) for k in order]
        row = []
        for w,(miss,run) in zip(wires,loose):
            m,l = stats([x in images[prev%3] for prev,x in zip([66]+w,w)])
            assert m >= miss and l <= run
            for sign in signs:
                plain = transform(w, order, sign, True)
                e,r = stats([ALPHABET[p] in chars for p in plain])
                assert e >= m and r <= l
            row.append([m,l])
        routed.append(row)
    result = dict(absent=sorted(set(range(83))-broad),free=loose,
                  free_total=sum(m for m,_ in loose),free_longest=max(l for _,l in loose),
                  routed_total=min(sum(m for m,_ in row) for row in routed),
                  routed_longest=max(l for row in routed for _,l in row),
                  routed_panel_min=[min(m for m,_ in col) for col in zip(*routed)],
                  routed_rows=routed)
    return result


def translations(wires,signs):
    base = support(HEAD,''.join(KEYS),signs)
    width = len(base)
    assert any(all((start+i)%83 in base for i in range(width)) for start in range(83))
    cells = sum(wires,[])
    freq = [cells.count(i) for i in range(83)]
    by_width = [sum(freq[(i+t)%83] for t in range(width)) for i in range(83)]
    by_shift = [sum((x-t)%83 in base for x in cells) for t in range(83)]
    assert sorted(by_shift) == sorted(by_width)
    return dict(width=width,forced=len(cells)-max(by_width))


def main():
    start = monotonic()
    _,_,wires = load()
    result = {}
    for name,chars in SETS.items():
        result[name] = {}
        for label,signs in SIGNS.items():
            r = bounds(wires, chars, signs)
            if name == "HEAD":
                r["translated"] = translations(wires,signs)
            result[name][label] = r
            print(name,label,{k:v for k,v in r.items() if k not in ("routed_rows","absent")})
    (OUT/"support.json").write_text(json.dumps(result)+"\n")
    print(monotonic()-start)


if __name__ == "__main__":
    main()
