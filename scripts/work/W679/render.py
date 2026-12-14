"""Render survivor decodes: all distinct streams to generated text; top-IoC ones with fixed frequency-rank naming."""
import json, pickle, sys, os
from collections import Counter
out = sys.argv[1]
streams = pickle.load(open(os.path.join(out, 'streams.pkl'), 'rb'))
EN = ' ETAOINSHRDLCUMWFGYPBVKJXQZ'
FI = ' AITNESLOKUÄMVRJHYPDÖGBFCWÅQXZ'
def ioc(seq):
    n = len(seq); c = Counter(seq); return sum(v*(v-1) for v in c.values())/(n*(n-1))
rows = []
with open(os.path.join(out, 'all_survivor_decodes.txt'), 'w', encoding='utf-8') as f:
    for k, (key, names) in enumerate((kk, vv) for kk, vv in streams.items() if all(x is not None for t in kk for x in t)):
        f.write('## %d %s\n' % (k, ' '.join(names)))
        for m, t in enumerate(key):
            f.write(' '.join(map(str, t)) + '\n')
        allt = [x for t in key for x in t]
        rows.append((max(ioc(t) for t in key if len(t) > 1), k, names, key))
rows.sort(reverse=True)
with open(os.path.join(out, 'top_rendered.txt'), 'w', encoding='utf-8') as f:
    for v, k, names, key in rows[:12]:
        allt = [x for t in key for x in t]
        rank = [x for x, _ in sorted(Counter(allt).items(), key=lambda z: (-z[1], z[0]))]
        f.write('## stream %d maxIoC %.4f settings %s\n' % (k, v, ' '.join(names[:6])))
        for lab, A in (('EN', EN), ('FI', FI)):
            name = {x: (A[i] if i < len(A) else '·') for i, x in enumerate(rank)}
            for m, t in enumerate(key):
                f.write('%s %d |%s|\n' % (lab, m, ''.join(name[x] for x in t)))
print(len(rows))
