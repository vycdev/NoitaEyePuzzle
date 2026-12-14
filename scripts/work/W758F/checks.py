"""W758F checks 1-3 (synthetic only): implementation 2 agreement, no doubles + pool decoding, early stop = full."""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L
import indep

t0 = time.time()
rng = random.Random(758001)
res = {}
for rule in L.RULES:
    agree = cases = imposs = glyphs = 0
    for _ in range(300):
        lang, A, alloc = rng.choice(L.CELLS)
        text, al = L.book(lang)
        ctx = L.make_ctx(rng, lang, A, alloc)
        st = L.init_state(rule, ctx, rng)
        init = list(st[1]) if rule == 'T5' else st[1]
        e2 = indep.Enc(rule, ctx.B, ctx.pid, A, init)
        o = rng.randrange(len(text) - 61)
        letters = text[o:o + 60]
        out1, out2, f1, f2 = [], [], None, None
        for i, x in enumerate(letters):
            try:
                out1.append(L.step(rule, ctx, st, x))
            except L.Impossible:
                f1 = i
                break
        for i, x in enumerate(letters):
            try:
                out2.append(e2.emit(x))
            except ValueError:
                f2 = i
                break
        cases += 1
        imposs += f1 is not None
        assert out1 == out2 and f1 == f2, (rule, lang, A, alloc, out1, out2, f1, f2)
        assert all(a != b for a, b in zip(out1, out1[1:])), (rule, 'double')
        assert [ctx.pid[g] for g in out1] == list(letters[:len(out1)]), (rule, 'decode')
        agree += 1
        glyphs += len(out1)
    early_eq = 0
    for i in range(200):
        lang, A, alloc = rng.choice(L.CELLS)
        k = rng.randint(1, 4)
        seed = rng.randrange(1 << 30)
        m1 = L.trial(random.Random(seed), rule, lang, A, alloc, k, early=True)
        m2 = L.trial(random.Random(seed), rule, lang, A, alloc, k, early=False)
        assert m1 == m2, (rule, seed, m1, m2)
        early_eq += 1
    res[rule] = dict(cases=cases, agree=agree, glyphs=glyphs, impossible_cases=imposs, early_stop_equal=early_eq)
    print(rule, res[rule], flush=True)
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(L.OUT / 'checks.json', 'w'), indent=1)
print('all checks passed', res['seconds'])
