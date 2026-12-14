"""Development packets with the menu truncated to the first m cuts (banks <= 95 only)."""
import json, sys, random
import partA
from w685lib import seeded_deck, domains, encrypt, normalize_text, alphabet, BODY_LENS
lo, hi, m, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
assert hi <= 95
D, H = seeded_deck()
jobs, banklog = partA.build(D, H, nbank=hi + 1)
texts = normalize_text('kal_fi.txt', 'FI')
alpha = alphabet('FI')
pk = []
for b in banklog:
    if b.get('cell') != 3 or b.get('status') != 'accepted' or not (lo <= b['bank'] <= hi):
        continue
    Q, cuts, readers = b['Q'], b['cuts'][:m], b['readers']
    menu = [[Q[(j + k) % 83] for j in range(83)] for k in cuts]
    dom = domains(readers, menu, True)
    if any(not dom[r] for r in readers):
        continue
    text = texts[20000 + 1027 * b['bank']: 20000 + 1027 * (b['bank'] + 1)]
    bodies, pos = [], 0
    for L in BODY_LENS:
        bodies.append([alpha.index(ch) for ch in text[pos:pos + L]]); pos += L
    rng = random.Random(729000 + b['bank'])
    fixed = {r: rng.choice(dom[r]) for r in readers}
    for plant in ('fixed', 'changing'):
        ch = (lambda r: fixed[r]) if plant == 'fixed' else (lambda r: rng.choice(dom[r]))
        cards = [encrypt(D, readers, menu, body, ch)[0] for body in bodies]
        pk.append(dict(cell=3, bank=b['bank'], plant=plant, R=sorted(readers), menu=menu,
                       panels=[[D.index(c) for c in w] for w in cards]))
json.dump(pk, open(out, 'w')); print(len(pk))
