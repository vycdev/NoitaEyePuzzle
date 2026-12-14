"""Planted English/Finnish encodings for W711 (seed Random(711))."""
import random
import re
from collections import Counter
from w711lib import src, encode, EYE_TAIL

EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
_cache = {}


def corpus(lang):
    if lang not in _cache:
        alpha = EN if lang == "EN" else FI
        raw = open(src("kal_en.txt" if lang == "EN" else "kal_fi.txt"), encoding="utf-8").read().upper()
        letters = alpha[:-1]
        t = re.sub("[^" + letters + "]+", " ", raw)
        _cache[lang] = t
    return _cache[lang]


def plant_partition(rng, A, letters, freq, doubled, nslots=83):
    """Random contiguous partition: frequent letters get >=2 cards, 2-3 mid-rare occurring letters that are never
    doubled in the plant text get a single card (a singleton cannot follow itself)."""
    occurring = [c for c in sorted(letters, key=lambda c: -freq.get(c, 0)) if freq.get(c, 0) > 0]
    absent = [c for c in letters if freq.get(c, 0) == 0]
    rare = [c for c in occurring[8:] if c not in doubled]
    nsing = min(len(rare), rng.choice([2, 3]))
    singles = set(rng.sample(rare, nsing)) if nsing else set()
    sizes = {}
    for c in letters:
        sizes[c] = 1 if (c in singles or c in absent) else 2
    left = nslots - sum(sizes.values())
    assert left >= 0
    multi = [c for c in letters if c not in singles and c not in absent]
    for _ in range(left):
        sizes[rng.choice(multi)] += 1
    order = list(letters)
    rng.shuffle(order)
    pools, a = [], 0
    for c in order:
        pools.append((a, a + sizes[c] - 1))
        a += sizes[c]
    assert a == nslots
    return pools, order


def make_plant(rng, lang, A, B, s0, law, frame, lengths):
    text = corpus(lang)
    alpha = EN if lang == "EN" else FI
    letters = list(alpha)
    if A > len(letters):
        letters += [chr(0x3B1 + i) for i in range(A - len(letters))]  # never occurring
    assert len(letters) == A
    off = 3 if frame == "c3" else 1
    rows = []
    for L in lengths:
        st = rng.randrange(len(text) - 2000)
        rows.append(text[st:st + L - off])
    freq = Counter("".join(rows))
    doubled = {r[i] for r in rows for i in range(1, len(r)) if r[i] == r[i - 1]}
    pools, order = plant_partition(rng, A, letters, freq, doubled)
    ct = encode(B, pools, order, rows, s0, law, frame)
    return {"pools": pools, "order": order, "text": rows, "cipher": ct}
