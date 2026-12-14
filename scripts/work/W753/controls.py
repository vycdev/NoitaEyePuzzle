"""Finite direct encoders vs both decision procedures. Prose and wire tests."""
from collections import Counter
import itertools as it
import random
import time

from decision import WordTest, characters
import frames as F

start = time.process_time()
rng = random.Random(753)
tests = Counter()


def direct(n, a, lens, k, minimum):
    """Enumerate all plaintexts, all injections, and all shift vectors."""
    def legal(m):
        for row in it.product(range(a), repeat=m):
            chunks = "".join(" " if v == 0 else "x" for v in row).split(" ")
            if chunks[-1] == "":
                chunks.pop()
            if all(minimum <= len(word) <= k for word in chunks):
                yield row

    found = set()
    for words in it.product(*(legal(m) for m in lens)):
        depth = max(row[:-1].count(0) for row in words) + 1
        for code in it.permutations(range(n), a):
            for shifts in it.product(range(n), repeat=depth):
                found.add(tuple(bytes((code[v]+shifts[row[:j].count(0)]) % n
                                      for j, v in enumerate(row)) for row in words))
    return found


def tiny():
    for n, lens in [(3, (3, 2)), (4, (3, 2)), (3, (2, 1, 2))]:
        for a in range(2, n+1):
            for k, minimum in [(1, 1), (2, 1), (2, 0)]:
                allowed = direct(n, a, lens, k, minimum)
                tests["finite_menus"] += 1
                for rows in it.product(*(map(bytes, it.product(range(n), repeat=m)) for m in lens)):
                    expected = rows in allowed
                    fast = WordTest(rows, n).decide(a, k, minimum)
                    assert fast["ok"] == expected
                    tests["finite_packets"] += 1
                    tests["finite_yes" if expected else "finite_no"] += 1
                    for space in range(n):
                        assert characters(rows, a, k, minimum, n, space)["ok"] == expected
                        tests["explicit_space"] += 1
    # Longer mixed examples exercise state merging with different sets.
    for _ in range(3000):
        n = rng.randrange(3, 10)
        a = rng.randrange(2, n+1)
        k = rng.randrange(1, 7)
        rows = [bytes(rng.choices(range(n), k=rng.randrange(1, 16)))
                for _ in range(rng.randrange(1, 5))]
        fast = WordTest(rows, n).decide(a, k)
        assert fast["ok"] == characters(rows, a, k, modulus=n, space=rng.randrange(n))["ok"]
        for reason in ("equal", "superset"):
            tests[reason] += fast["counts"].get(reason, 0)
        tests["random"] += 1
    for a in (27, 30, 37):
        # Nine disjoint five-letter panels. Even if one panel hits, the
        # other eight need 40 distinct letters in word zero.
        rows = [bytes(range(5*i, 5*i+5)) for i in range(9)]
        for packet in [(row,) for row in rows] + [rows]:
            assert WordTest(packet).decide(a)["ok"] == (len(packet) == 1)
            assert characters(packet, a, space=79)["ok"] == (len(packet) == 1)
            tests["joint_or_single"] += 1
    # A shift cannot split a constant row without forcing a leading space.
    for m in (1, 32, 33):
        packet = [bytes([12]) * m]
        assert WordTest(packet).decide(2)["ok"] == (m <= 32)
        assert characters(packet, 2, space=65)["ok"] == (m <= 32)
        tests["length"] += 1
    for m in (32, 33):
        rows = [bytes([55])*m + bytes([17])]
        assert WordTest(rows).decide(2)["ok"] == (m == 32)
        assert characters(rows, 2, space=38)["ok"] == (m == 32)
        tests["terminal"] += 1
    assert characters([bytes([1, 2, 3])], 3, ceiling=0)["ok"] is None
    assert WordTest([bytes([1, 2, 3])]).decide(3, ceiling=0)["ok"] is None


def sample(book):
    while True:
        t = rng.randrange(len(book)-140)
        t = book.index(" ", t) + 1
        part = book[t:t+130]
        if len(part) == 130 and max(map(len, part.split())) <= 32:
            return part


def prose():
    books = [F.K.normalize_text(b.read_text(), F.K.ALPHA[i]) for i, b in enumerate(F.BOOKS)]
    for frame in F.frames(140):
        for lang, alphabet in F.K.ALPHA.items():
            texts = [sample(books[lang])[:rng.randint(80, 130)] for _ in range(9)]
            texts[0] = texts[0][:texts[0].rindex(" ")+1]
            texts[1] = texts[1].rstrip()
            assert texts[0].endswith(" ") and texts[1][-1] != " "
            assert len({t.index(" ") for t in texts}) > 1
            codes = dict(zip(alphabet, rng.sample(range(82), len(alphabet))))
            shifts = rng.sample(range(82), 70)
            rows = F.plant(frame, texts, codes, shifts)
            assert WordTest(rows).decide(len(alphabet), deadline=start+1500)["ok"]
            assert characters(rows, len(alphabet), space=codes[" "], deadline=start+1500)["ok"]
            tests["scattered_"+F.K.LANGS[lang]] += 1
            tests["scattered_events"] += sum(map(len, texts))
            for la, key, mode, fixed, digits in F.literal_menu():
                if la != lang:
                    continue
                zs = F.plant(frame, texts, fixed, digits)
                for row, text in zip(zs, texts):
                    assert F.decode(row, fixed, digits) == F.replay(row, la, key, mode)[0] == text
                    tests["literal_panels"] += 1
                    tests["literal_events"] += len(text)
            F.guard(start)
    # Consecutive and leading spaces, a 33-letter word and more than a full cycle.
    for la, key, mode, fixed, digits in F.literal_menu():
        text = "  " + "A"*33 + " B"*30 + "  "
        z, = F.plant(frame, [text], fixed, digits)
        assert F.decode(z, fixed, digits) == F.replay(z, la, key, mode)[0] == text
        tests["unfiltered"] += 1


if __name__ == "__main__":
    tiny()
    print(tests, flush=True)
    prose()
    tests["cpu_s"] = time.process_time()-start
    print(tests)
    F.save("controls.json", tests)
