import json, sys
sys.path.insert(0, '.')
import w767lib as L
pre = json.load(open('main0.json'))['rows'] + json.load(open('main1.json'))['rows']
T = {(r['law'], r['lang'], r['k']): r['main'] for r in pre if r['base'] == 'D' and r['frame'] == 'c1'}
def single(law, lang, k, Q, Lv):
    m = T[(law, lang, k)]
    c = sum(v for x, v in m['hist'][str(Q)].items() if x != 'cens' and int(x) <= Lv)
    return c / m['n']
for f in sys.argv[1:]:
    rows = json.load(open(f))['rows']
    laws = sorted(set(r['law'] for r in rows), key=lambda x: L.LAWS.index(x))
    for law in laws:
        out = []
        for lang in ('en', 'fi'):
            rs = [r for r in rows if r['law'] == law and r['lang'] == lang]
            e1 = max(r['joint'] / r['n'] for r in rs if r['shape'] == 'E1W1')
            e4 = max(r['joint'] / r['n'] for r in rs if r['shape'] == 'E4E5')
            s1 = max(single(law, lang, k, 4, 4) for k in (1, 2, 3, 4)) * max(single(law, lang, k, 13, 4) for k in (1, 2, 3, 4))
            s4 = max(single(law, lang, k, 3, 4) for k in (1, 2, 3, 4)) * single(law, lang, 1, 3, 1)
            Tt = e1 * e4; Ts = s1 * s4
            out.append('%s: E1/W1 joint %.3f vs fresh %.3f; E4/E5 joint %.3f vs fresh %.3f; T %.3g vs %.3g; p %.3g' % (lang, e1, s1, e4, s4, Tt, Ts, L.fisher_bound(Tt, 2) if Tt > 0 else 0))
        print(law, ' | '.join(out))
