"""D: adapters for existing autokey, insertion and held-site decoders."""
from itertools import product
from time import perf_counter

import tier1_game_seeded_keyword_autokey as auto
import tier1_keyword_deck as insertion
import tier1_keyword_xgak as xgak
from literal import (I, PM, S, EN, FI, C0, PANELS, data, digest, GEN, inv, save,
                     decode_positions, encrypt_positions)
from replay import draws, shuffle
from reserved import initial


def autokey(texts, d, sign):
    lookup = auto.invert(d)
    full = auto.display_table("", "complete82", "base")
    signed = auto.display_table("", "signed30", "base")
    rows = []
    for m, wire in enumerate(texts):
        v = auto.decrypt(wire, lookup, sign)
        assert auto.encrypt(v,d,sign) == wire
        # The primer's own difference from 0 need not be a letter.
        assert 0 not in v[1:]
        t = "".join(full[x] for x in v[1:])
        assert "\ufffd" not in t
        cursor = d.index(C0[m])
        check = [d[cursor]]
        for ch in t:
            cursor = (cursor+sign*(auto.CANON82.index(ch)+1)) % 83
            check.append(d[cursor])
        assert check == wire
        u = "".join(signed[x] for x in v[1:])
        if "\ufffd" not in u:
            assert auto.encrypt([v[0]]+[signed.index(ch) for ch in u], d, sign) == wire
            print("signed",u)
        rows.append((t,u.count("\ufffd"),u[15:].count("\ufffd")))
    return rows


def held(n, kind):
    d,s = initial(n)
    r = PM(s)
    alt = draws(S,n)
    qs = []
    for j in range(83 if kind == "xgak" else 1):
        q = r.shuffle(I[1:])
        assert q == shuffle(alt, I[1:])
        qs.append(q)
    return xgak.action_bank(qs if kind == "xgak" else qs*83)


def spread(wire, d, mode, action):
    if mode in (0,82):
        row = insertion.decrypt(wire,d,insertion.ALPHABET,mode)
        positions = inv(d)
        # Reconstruct the card by its current slot, then shift the interval.
        for c, x in zip(wire,row["observed_ranks"]):
            assert positions.index(x) == c
            positions = [mode if y == x else y+1 if mode <= y < x
                         else y-1 if x < y <= mode else y for y in positions]
        return row["plaintext_with_UNKNOWN"]
    readings, wrong = xgak.decode_positions(wire,d,action)
    z, last = decode_positions(wire,d,action)
    assert encrypt_positions(z,d,action) == (wire,last)
    assert readings == [xgak.RANKS.index(x) if x in xgak.RANKS else None for x in z]
    assert sum(wrong.values()) == readings.count(None)
    t = "".join(xgak.ALPHABET[a] if a is not None else "\ufffd" for a in readings)
    if not wrong:
        assert xgak.encrypt(t,d,xgak.ALPHABET,action) == wire
    return t


def main():
    before = perf_counter()
    d = list(initial(82)[0])
    nxt = PM()
    assert d == nxt.shuffle()
    keys = [("D",d), ("next",nxt.shuffle()), ("nine",list(initial(9)[0])), ("P",inv(d))]
    tests = []
    for (name, book), sign in product(keys, (1,-1)):
        synthetic = []
        for m, c in enumerate(C0):
            text = auto.ALPHABET30+EN+FI
            v = [sign*book.index(c) % 83] + [auto.PALETTE30[auto.ALPHABET30.index(ch)] for ch in text]
            wire = auto.encrypt(v,book,sign)
            assert auto.decrypt(wire,auto.invert(book),sign) == v
            assert wire[0] == c
            synthetic.append(wire)
        tests.append((name,sign))
    machines = []
    for n, rotate, mode in product((9,82),(False,True),(0,82,"gak","xgak")):
        action = held(n,mode) if isinstance(mode,str) else None
        deck = list(initial(n)[0])
        if rotate:
            deck = deck[74:]+deck[:74]
        text = insertion.ALPHABET+EN+FI
        if mode in (0,82):
            c = insertion.encrypt(text,deck,insertion.ALPHABET,mode)
        else:
            c = xgak.encrypt(text,deck,xgak.ALPHABET,action)
        assert spread(c,deck,mode,action) == text
        machines.append((n,rotate,mode,action))
    print("controls",len(tests)*9,len(machines))
    wires = data()
    signed, invalid = [], []
    path = GEN/"alternate.txt"
    GEN.mkdir(exist_ok=True, parents=True)
    with path.open("w") as f:
        for (name, book), sign in product(keys, (1,-1)):
            rows = autokey(wires,book,sign)
            print(name,sign,file=f)
            for tag,(t,_,_) in zip(PANELS,rows):
                print(tag,t[:15]+"|"+t[15:],file=f)
            signed.append([name,sign,[row[1:] for row in rows]])
        for n,rotate,mode,action in machines:
            for start in (1,2,16):
                counts = []
                for m, wire in enumerate(wires):
                    book = list(initial(n)[0])
                    if rotate:
                        book = book[74+m:]+book[:74+m]
                    t = spread(wire[start:],book,mode,action)
                    if "\ufffd" not in t:
                        print(n,rotate,mode,start,PANELS[m],t,file=f)
                    counts.append([t.count("\ufffd"),t[16-start:].count("\ufffd")])
                invalid.append([n,rotate,mode,start,counts])
    print("minimum invalid, all/body", [[min(z[j] for row in a for z in row[-1])
                                        for j in (0,1)] for a in (signed,invalid)])
    save("alternate.json",dict(controls=len(tests)*9+len(machines),settings=2*len(signed)+len(invalid),
                               signed=signed, spread=invalid,file=digest(path),
                               seconds=round(perf_counter()-before,5)))


if __name__ == "__main__":
    main()
