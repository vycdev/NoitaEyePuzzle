"""Copied1186 full-size segmented puzzle plants; task-local source pins."""
from cs1221_models import *
import unicodedata
from cs1221_stat import geometry
NAMES,FORKS,EDGES=geometry()
def fork(a,b):return FORKS[min(a,b),max(a,b)]
TREE=[(a,b,f)for(a,b),f in FORKS.items()]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
@lru_cache(None)
class Corpus:

    def __init__(self, lang, mode='A27', book=None):
        self.rows = []
        self.abc = 'abcdefghijklmnopqrstuvwxyzåäö ' if mode == 'A30' else ABC if mode != 'A26' else ABC[:26]
        for x in read(R / 'SOURCES1221.json')['books']:
            if x['language'] != lang or x['book'] != book:
                continue
            body = (ROOT / x['body']['path']).read_text().lower()
            if mode == 'A30':
                txt = re.sub('[^a-zåäö]+', ' ', unicodedata.normalize('NFC', body)).strip()
            else:
                txt = re.sub('[^a-z]+', ' ', unicodedata.normalize('NFKD', body).encode('ascii', 'ignore').decode()).strip()
            if mode == 'A26':
                words = txt.split()
                starts = list(itertools.accumulate([0] + list(map(len, words))))[:-1]
                txt = ''.join(words)
            else:
                starts = [m.start() for m in re.finditer('(?<![^ ])[a-zåäö]', txt)]
            starts = [s for s in starts if s + 140 < len(txt)]
            assert len(starts) > 100
            self.rows.append((x['book'], txt, starts))

    def draw(self, rng, n):
        bid, txt, ss = rng.choice(self.rows)
        off = rng.choice(ss)
        return (txt[off:off + n], dict(book=bid, offset=off, length=n, word_boundary=True))

def source_packet(lang, seed, mode='A27', form=False, book=None, full=False):
    rng = random.Random(seed)
    c = Corpus(lang, mode, book)
    rows = []
    prov = []
    for n in L:
        s, p = c.draw(rng, n)
        rows.append(s)
        prov.append([dict(start=0, **p)])
    for b in range(1, 9):
        f = max((fork(i, b) for i in range(b)))
        i = next((i for i in range(b) if fork(i, b) == f))
        for _ in range(10000):
            suffix, p = c.draw(rng, L[b] - f)
            s = rows[i][:f] + suffix
            if all((s[fork(j, b)] != rows[j][fork(j, b)] for j in range(b))):
                break
        else:
            raise RuntimeError('fork sampling exhausted')
        rows[b] = s
        prov[b] = [dict(inherited_body=i, end=f), dict(start=f, **p)]
    for start, end, eq in [(24, 28, False), (28, 32, True), (32, 36, False), (36, 49, True)]:
        if eq:
            s = rows[0][start:end]
            p = dict(inherited_body=0)
        else:
            for _ in range(10000):
                s, p = c.draw(rng, end - start)
                if all((x != y for x, y in zip(s, rows[0][start:end]))) and (start != 24 or s[0] != rows[2][24]):
                    break
            else:
                raise RuntimeError('mask sampling exhausted')
        rows[1] = rows[1][:start] + s + rows[1][end:]
        prov[1].append(dict(start=start, end=end, **p))
    if form:
        template = ' the same' if lang == 'EN' else ' sama sana'
        template = template[-9:]
        assert len(template) == 9
        for b in range(9):
            rows[b] = rows[b][:40] + template + rows[b][49:]
    for group, starts in [([0, 1, 2], [54, 57, 60]), ([3, 4, 5, 6, 7, 8], [50, 52, 54, 56, 58, 60])]:
        core = rows[group[0]][starts[0]:starts[0] + 34]
        for b, st in zip(group[1:], starts[1:]):
            if full:
                rows[b] = rows[b][:st] + core + rows[b][st + 34:]
            else:
                keep=read(R/'SKELETON1221.json')['kept_offsets'][str(group[0])]
                rr=list(rows[b])
                for off in keep:rr[st+off]=core[off]
                rows[b]=''.join(rr)
    assert all((next((t for t, (a, b) in enumerate(zip(rows[i], rows[j])) if a != b)) == f for i, j, f in TREE))
    assert [a == b for a, b in zip(rows[0][:49], rows[1][:49])] == MASK
    return ([[c.abc.index(x) for x in s] for s in rows], prov)
