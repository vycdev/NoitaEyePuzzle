"""Dump W675 legal.py 'continue' shared banks (control for W697 V0)."""
import json, legal
out = {}
for n in (27, 30):
    for mixed in (False, True):
        for c in (1, 2, 3, 5, n):
            d = legal.Draws('continue', None)
            read, qs = legal.shared(d, n, c, mixed)
            key = f"{n}_{'mix' if mixed else 'plain'}_{'full' if c == n else 'class%d' % c}"
            out[key] = dict(read=list(read), qs=[list(q) for q in qs], used=d.used)
json.dump(out, open('../../../../w675_ref_banks.json', 'w'))
print(len(out), 'banks dumped')
