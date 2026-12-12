"""Integrated controls and interval replay of upper witnesses."""
from screen import scan, replay, score, PAIRS, eye, OUT, save
from collections import Counter
import json,time

start = time.monotonic()
checks = Counter()
for k in (2,3):
    for known in (0,1):
        word = 'ABCDEFGHI'
        mid = ('E'*((k-1)*known)).ljust(19,'J')
        span = word+mid+word
        # Independently use rotated lists, without the tagging function.
        decks = {c:list(range(i*k,(i+1)*k)) for i,c in enumerate('ABCDEFGHIJ')}
        g = []
        for c in span:
            g.append(decks[c].pop())
            decks[c].insert(0,g[-1])
        assert set(g[:9])&set(g[28:]) == ({g[4]} if known else set())
        assert g[32] in g[:28] if known else g[32] not in g[:28]
        for offset in range(1,21):
            pre = 'Q'*offset
            book = [[pre,word,mid,word,'RT']]
            assert scan(book)==replay(book)==(offset+3,1,[(1,offset,1,' '.join(book[0][1:4]))])
            for bad in (False,True):
                signs = g.copy()
                if bad:
                    signs[32] = g[1]
                tested = [score(span,signs,p) for p in (2,3)]
                exact = [x['forecast'] for x in tested if x['errors']==0]
                assert exact==([] if bad else [known])
                assert tested[k-2]['forecast']==known
                assert max(exact,default=0)==(0 if bad else known)
                checks['damaged' if bad else 'clean'] += 1
            for alt in [[[pre,word[:3],word[3:],mid,word,'RT']],
                        [[pre,word,mid,word+'RT']],
                        [[pre,word,mid],[word,'RT']],
                        [[pre,word,mid+'X',word,'RT']]]:
                assert scan(alt)==replay(alt) and not scan(alt)[2]
                checks['boundary'] += 1

g = eye()
def errors(seq,period):
    return [(i,j) for i,j in PAIRS if (g[i]==g[j])!=(
        seq[i]==seq[j] and seq[i:j].count(seq[i])%period[seq[i]]==0)]

bounds = json.loads((OUT/'bounds.json').read_text())
for name in ['two','three','mixed','free']:
    b = bounds[name]
    seq = b['abstract_word']+b['bridge']+b['abstract_word']
    p = {i:b['word_periods'].get(str(i),b['bridge_period']) for i in seq}
    e = errors(seq,p)
    assert e==list(map(tuple,b['error_pairs'])) and len(e)==b['bound']
    checks['pair'] += 1
damage = json.loads((OUT/'damage.json').read_text())
lower = json.loads((OUT/'certify.json').read_text())['replay']
for name,r in damage['abstract'].items():
    seq = r['abstract_letters']
    e = errors(seq,dict.fromkeys(seq,int(name[0])))
    assert e==list(map(tuple,r['pairs']))
    assert len(set(r['deleted']))==lower[name]['cell_lower']
    assert all(i in r['deleted'] or j in r['deleted'] for i,j in e)
    checks['mask'] += 1
print(checks)
save('controls.json',dict(checks=checks,seconds=time.monotonic()-start))
