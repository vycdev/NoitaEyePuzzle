"""Synthetic only (no Eye data): after an aligned one- or four-letter substitution, how many glyphs until the
two encodings under the W758 rule return exactly (generator states merge)? Kruskal-style coalescence."""
import json, random, statistics, time
from collections import Counter
from w758lib import *
rng = random.Random(7580)
dl = deal()
def partition(A):
    lab = list(range(83)); rng.shuffle(lab)
    pools = [[lab[i]] for i in range(A)]
    for c in lab[A:]:
        rng.choice(pools).append(c)
    return [set(p) for p in pools]
def enc(B, s, law, pool, text, bar):
    out, states = [], []
    for ch in text:
        g, s = encode_request(B, s, pool[ch], bar, law)
        if g is None:
            return None, None
        out.append(g); states.append(s); bar = g
    return out, states
res = {}
t0 = time.time()
for lang in ('EN', 'FI'):
    text, alpha = book(lang)
    for k in (1, 4):
        lens, never, glyph_lens = [], 0, []
        trials = 0
        while trials < 400:
            stop = rng.choice([9, 82, 83]); law = rng.choice('RF')
            B, s = dl[stop]; s0 = advance(s, rng.randrange(65536))
            pools = partition(len(alpha)); pool = {ch: pools[i] for i, ch in enumerate(alpha)}
            st = rng.randrange(len(text) - 200)
            a = text[st:st + 90]
            b = list(a)
            for i in range(10, 10 + k):
                b[i] = rng.choice([c for c in alpha if c != a[i]])
            b = ''.join(b)
            ga, sa = enc(B, s0, law, pool, a, 5)
            gb, sb = enc(B, s0, law, pool, b, 5)
            if ga is None or gb is None:
                continue
            trials += 1
            f = next(i for i in range(90) if ga[i] != gb[i])
            m = next((i for i in range(10 + k - 1, 90) if sa[i] == sb[i]), None)
            if m is None:
                never += 1
                continue
            # glyph positions from first difference through the last differing glyph
            last = max(i for i in range(90) if ga[i] != gb[i])
            lens.append(m - f + 1)      # requests from first differing glyph to the merge (inclusive)
            glyph_lens.append(last - f + 1)
        q = sorted(glyph_lens)
        res[f'{lang}_edit{k}'] = dict(trials=trials, merged=len(lens), never_within_90=never,
                                     fork_glyphs_median=statistics.median(q), fork_glyphs_q10=q[len(q)//10], fork_glyphs_q90=q[9*len(q)//10],
                                     share_le_4=sum(x <= 4 for x in glyph_lens)/trials, share_le_k=sum(x <= k for x in glyph_lens)/trials,
                                     merge_requests_median=statistics.median(lens))
        print(lang, k, res[f'{lang}_edit{k}'], flush=True)
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(OUT / 'resync.json', 'w'), indent=1)
