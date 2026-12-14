"""Positive controls for the exact pairing used to re-run W725's one-tail result: E1 tail retained, independent
backward machine (automata.alternate, E1 first), XOR engine (copy_audit.cpp). D gather c1 and c3 only.
Bilingual small-support copies must stay live; full 37-rank plants (first 19 letters bit 1) must keep their
forced first path live."""
import json, random
import both
from both import cells, COPY, job, native
from automata import alternate, pack, equivalent
from model import ALPHA, KEYWORDS, books, encode, literal
rng = random.Random(7482)
pick = ('D-g-c1-m3', 'D-g-c3-m3')
small = 0; full = 0; differ = 0
for lang, book, _ in books():
    for c in cells([3]):
        if c.name not in pick: continue
        for _ in range(4):
            off = rng.randrange(len(book) - 400)
            excerpt = book[off:off + 120]
            key = literal(lang, KEYWORDS[lang], rng.randrange(82))
            letters = 'AIMNOSTU '
            s = ''.join(letters[ALPHA[lang].index(ch) % len(letters)] for ch in excerpt)
            right = list(s)
            for k in (*range(25, 29), *range(33, 37)):
                t = k - c.start
                right[t] = rng.choice([x for x in letters if x != s[t] and key[x][1] ^ key[s[t]][1] == lang])
            ws = [encode(c, i, text, key) for i, text in enumerate((s[:99 - c.start], right[:103 - c.start]))]
            differ += any(ws[0][k] != ws[1][k] for k in COPY if k < len(ws[1]))
            a = pack(c, ws); b = alternate(c, ws); assert equivalent(a, b)
            assert native([job(b, 9, 5, 3)], True)[0][0] == 1
            small += 1
for c in cells([3]):
    if c.name not in pick: continue
    for _ in range(4):
        key = {i: (r, 1 if i < 19 else rng.randrange(2)) for i, r in enumerate(rng.sample(range(82), 37))}
        s = list(range(19)) + [rng.randrange(19) for _ in range(30)] + list(range(19, 37)) + [rng.randrange(37) for _ in range(99 - c.start - 67)]
        right = s[:50 - c.start] + [rng.randrange(37) for _ in range(103 - 50)]
        for k in (*range(25, 29), *range(33, 37)):
            i = k - c.start
            right[i] = (s[i] + 1) % 19
        ws = [encode(c, i, text, key) for i, text in enumerate((s, right))]
        a = pack(c, ws); b = alternate(c, ws); assert equivalent(a, b)
        v = native([job(b, 37, 19, 7, 20)], True)[0]
        assert v[6] == 1 and v[2] == 1, (c.name, v)
        full += 1
out = dict(small_support_live=small, small_glyphs_differ_in_copy=differ, full_37_first_path_live=full)
print(json.dumps(out)); open(both.GEN / 'etail_controls.json', 'w').write(json.dumps(out) + '\n')
