"""Finite forward oracle, boundary checks and 48 full practice packets."""
import itertools as it
import math
import random
import time
from collections import Counter
import model as m

F = m.F


def oracle(n, lens, size, maximum, a):
    # Direct enumeration. Zero names the space. All other names are letters.
    def texts(length):
        for v in it.product(range(size+1), repeat=length):
            lengths = list(map(len, "".join(" " if x == 0 else "x" for x in v).split(" ")))
            if lengths[-1] == 0:
                lengths.pop()
            if all(1 <= w <= maximum for w in lengths):
                yield v

    def forward(word, chart, digits):
        out = []
        prev, cur = [], []
        w = 0
        for ch in word:
            out.append((chart[ch]+digits[w]+a*sum(prev)) % n)
            if ch:
                cur.append(chart[ch])
            else:
                w += 1
                prev, cur = cur, []
        return bytes(out)

    all_rows = set()
    for packet in it.product(*(texts(length) for length in lens)):
        depth = 1+max(row[:-1].count(0) for row in packet)
        for letters in it.permutations(range(1, n), size):
            for digits in it.product(range(n), repeat=depth):
                all_rows.add(tuple(forward(row, (0,)+letters, digits) for row in packet))
    return all_rows


def sample_packets():
    rng = random.Random(828)
    frames = list(F.frames(150))
    books = [F.K.normalize_text(b.read_text(), F.K.ALPHA[i]) for i, b in enumerate(F.BOOKS)]
    for case in range(48):
        lang = case % 2
        frame = frames[case % 36]
        alpha = F.K.ALPHA[lang]
        a = (1, 81, 2, 41, 40, 37, 80, 57)[(case//2+lang) % 8]
        openings = ["FIRE", "WIND", "LIGHT"] if not lang else ["TULI", "VESI", "VALO"]
        digits = [81] + [rng.randrange(82) for _ in range(70)]
        while True:
            code = dict(zip(alpha, rng.sample(range(1, 82), len(alpha)-1)))
            code[" "] = 0
            h = [sum(code[ch] for ch in word) for word in openings]
            if (a*(h[0]-h[1])) % 82:
                break
        texts = []
        for i in range(9):
            while True:
                k = books[lang].index(" ", rng.randrange(len(books[lang])-220))+1
                t = openings[i]+" " if i < 3 else ""
                t += books[lang][k:k+rng.randrange(100, 133)]
                if i == 0:
                    t = t[:t.rindex(" ")+1]
                elif i == 1:
                    t = t.rstrip()
                if max(map(len, t.split())) <= 32 and "Q" not in t:
                    break
            texts.append(t)
        assert texts[0].endswith(" ") and not texts[1].endswith(" ")
        assert len(set("".join(texts))) < len(alpha)
        assert code[texts[0][0]]+digits[0] >= 82
        yield frame, texts, code, digits, a, lang


def plant(frame, texts, code, digits, a):
    rows = tuple(m.encode(t, code, digits, a) for t in texts)
    wires = [m.wire(frame, i, row) for i, row in enumerate(rows)]
    assert rows == F.unmask(frame, wires)
    assert [m.read(row, code, digits, a) for row in rows] == texts
    return rows


def main():
    start = time.process_time()
    counts = Counter()

    def compare(rows, a, size, expected, n=82, maximum=32):
        stats = []
        for func in (m.first, m.endpoints):
            d = m.check(func, rows, a, size, n, maximum, deadline=start+600)
            assert d["ok"] is expected, (rows, a, size, expected, d)
            counts[func.__name__+"_branches"] += d["branches"]
            stats.append(d["branches"])
        return stats

    tiny = []
    for n, lens in [(3, (3, 3)), (4, (3, 3)), (3, (5, 3)), (2, (5, 4, 3))]:
        for size, maximum, a in it.product(range(1, n), (1, 2), range(n)):
            good = oracle(n, lens, size, maximum, a)
            tiny.append([n, lens, size, maximum, a, len(good), n**sum(lens)])
            for packet in it.product(*(map(bytes, it.product(range(n), repeat=k)) for k in lens)):
                compare(packet, a, size, packet in good, n, maximum)
                counts["tiny_yes" if packet in good else "tiny_no"] += 1
    print(counts, flush=True)
    for func in (m.first, m.endpoints):
        assert m.check(func, (b"A",), 1, 1, limit=0)["ok"] is None
        assert m.check(func, (b"A",), 1, 1, deadline=0)["ok"] is None
        assert m.check(func, (b"B"*33,), 1, 1, limit=81)["ok"] is None
        assert m.check(func, (b"B"*33,), 1, 1, limit=82)["ok"] is False
    for a in (0, 1, 41, 81):
        compare((b"B"*32,), a, 1, True)
        compare((b"B"*33,), a, 1, False)
        compare((b"B"*32+b"A",), a, 1, True)
        compare((b"B"*33+b"A",), a, 1, False)
        compare(tuple(bytes(range(i, i+5)) for i in range(0, 45, 5)), a, 36, False)
    practice = []
    for frame, texts, code, digits, a, lang in sample_packets():
        rows = plant(frame, texts, code, digits, a)
        counts["events"] += sum(map(len, texts))
        counts["nonunit"] += math.gcd(82, a) > 1
        counts[F.K.LANGS[lang]] += 1
        nb = len(set(b"".join(bytes(code[c] for c in t) for t in texts)))-1
        stats = compare(rows, a, nb, True)
        practice.append([frame[0], lang, a, nb, list(map(len, texts)), stats,
                         F.digest(b"|".join(rows))])
        for la, key, mode, sign, fixed, cyc in m.menu():
            if la != lang:
                continue
            zs = plant(frame, texts, fixed, cyc, sign)
            assert [m.replay(z, la, key, mode, sign) for z in zs] == texts
            counts["literal_panels"] += len(zs)
            counts["literal_events"] += sum(map(len, zs))
    for la, key, mode, sign, fixed, cyc in m.menu():
        text = "  "+"A"*33+" B"*32+"  "
        z, = plant(frame, [text], fixed, cyc, sign)
        assert m.replay(z, la, key, mode, sign) == text
        counts["unrestricted"] += 1
    counts["cpu"] = time.process_time()-start
    assert counts["cpu"] < 600
    print(counts)
    m.save("practice.json", dict(tiny=tiny, full=practice, counts=counts))


if __name__ == "__main__":
    main()
