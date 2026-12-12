"""W486 literal trial. Run from repository root with python3 -B."""
import csv
import hashlib
import itertools as it
import json
from pathlib import Path
import random
import re
import sys
import time
from collections import Counter, deque

sys.path.insert(0, 'scripts')
import corpus

HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
KEY = [ABC.index(c) for c in 'MEDITATE']
MENU = list(it.product('LRS', [False, True], [True, False]))
OUT = Path('results/work/W486')
TMP = Path('generated/work_W486')


def inputs():
    data = corpus.load()
    csv_rows = list(csv.DictReader(Path('data/derived/trigrams.csv').read_text().splitlines()))
    expected, frames, shapes, payloads, physical = [], [], [], [], []
    for name in corpus.NAMES:
        body = data[name]
        tri = corpus.triangles(body['rows'])
        assert tri == body['trigrams']
        for t in tri:
            expected.append(dict(message=name, index=str(t['index']), row_pair=str(t['row_pair']),
                                 type=t['type'], digits_base5=''.join(map(str, t['digits'])),
                                 value=str(t['value'])))
        values = [int(x['digits_base5'], 5) for x in csv_rows if x['message'] == name]
        assert values == body['values'] and values[1] == 66
        frames.append(values[:2])
        payloads.append(values[2:])
        pairs = []
        for _, group in it.groupby(tri[2:], key=lambda t: t['row_pair']):
            centers = [(sum(2*c+r%2 for r, c in t['coordinates']), t['index']-2) for t in group]
            pairs.append([i for _, i in sorted(centers)])
        physical.append(pairs)
        rows = body['rows']
        lengths = [(len(a)+len(b))//3 for a, b in zip(rows[::2], rows[1::2])]
        lengths[0] -= 2
        assert lengths == list(map(len, pairs))
        shapes.append(lengths)
    assert expected == csv_rows
    chart = sorted({66}.union(*payloads))
    assert len(chart) == 83 and sum(map(len, payloads)) == 1018
    return frames, chart, [[chart.index(v) for v in x] for x in payloads], shapes, physical


def schedule(pairs, setting):
    side, reset, feedback = setting
    t = 0
    for pair in pairs:
        if reset:
            t = 0
        q = deque(pair)
        right = side == 'R'
        while q:
            yield q.pop() if right else q.popleft(), t
            if side != 'S':
                right = not right
            t += 1


def decode(cipher, visits, feedback):
    prev = 0
    plain = []
    for i, t in visits:
        plain.append((cipher[i] - KEY[t % 8] - (prev if feedback and t else 0)) % 83)
        prev = cipher[i]
    return plain


def inverse(lengths, setting):
    side, reset, _ = setting
    start = 0
    for n in lengths:
        for i in range(n):
            x = n-1-i if side == 'R' else i
            j = i if side == 'S' else min(2*x, 2*(n-x)-1)
            if n % 2 and i == n//2 and side != 'S':
                assert j == n-1
            yield start+j, start if reset else 0
        start += n


def encode(plain, lengths, setting):
    data = []
    for j, begin in inverse(lengths, setting):
        lo = begin if setting[2] else j
        data.append(sum(plain[h] + ord('MEDITATE'[(h-begin) % 8])-65
                        for h in range(lo, j+1)) % 83)
    return data


def plants():
    for book, start in [('english_pg5186', 'In primeval times'), ('finnish_pg7000', 'Mieleni minun')]:
        text = Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
        verse = text[text.index(start):][:1600].upper()
        clean = re.sub('[^A-ZÅÄÖ]+', ' ', verse)
        assert len(clean) >= 1018
        yield [ABC.index(c) for c in clean[:1018]]
    yield [x % 83 for x in range(1018)]


def controls(shapes, routes):
    checks = Counter()
    for setting, visits in zip(MENU, routes):
        for plant in plants():
            offset = 0
            for lengths, path in zip(shapes, visits):
                n = sum(lengths)
                p = plant[offset:offset+n]
                offset += n
                assert decode(encode(p, lengths, setting), path, setting[2]) == p
                checks['plant_panels'] += 1
        for lengths, path in zip(shapes, visits):
            inv = list(inverse(lengths, setting))
            assert sorted(x[0] for x in inv) == list(range(len(path)))
            for i, (j, begin) in enumerate(inv):
                assert path[j] == (i, j-begin)
                checks['inverse_cells'] += 1
    return checks


def influences(cipher, p, path, lengths, setting, checks):
    joins = set(list(it.accumulate(lengths))[:-1])
    for i, (j, _) in enumerate(inverse(lengths, setting)):
        c = cipher.copy()
        c[i] = (c[i]+1) % 83
        want = p.copy()
        want[j] = (want[j]+1) % 83
        cross = j+1 in joins
        if setting[2] and j+1 < len(p) and not (cross and setting[1]):
            want[j+1] = (want[j+1]-1) % 83
            if cross:
                checks['crossed'] += 1
        assert decode(c, path, setting[2]) == want
        checks['impulses'] += 1
        checks['join_impulses'] += cross


def shuffled(packet, marker, case):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W486|N|{case}'.encode()).digest(), 'big'))
    for body in packet:
        while True:
            x = body.copy()
            rng.shuffle(x)
            if all(a != b for a,b in zip([marker]+x, x)):
                assert Counter(x) == Counter(body)
                yield x
                break


def score(text):
    return max((len(x) for x in re.findall('[A-Za-zÅÄÖ ]+', text)), default=0)


def main():
    before = time.monotonic()
    frames, chart, packet, shapes, physical = inputs()
    routes = [[list(schedule(pairs, s)) for pairs in physical] for s in MENU]
    checks = controls(shapes, routes)
    scores, best, outputs = [], 0, {}
    for case in range(100):
        sample = list(shuffled(packet, chart.index(66), case)) if case else packet
        row = []
        for arm, (s, paths) in enumerate(zip(MENU, routes)):
            texts = []
            for frame, c, lengths, path in zip(frames, sample, shapes, paths):
                p = decode(c, path, s[2])
                if case == 0:
                    influences(c, p, path, lengths, s, checks)
                txt = ''.join(ABC[v] for v in p)
                texts.append(txt)
                replay = encode([ABC.index(ch) for ch in txt], lengths, s)
                assert [frame[0], 66]+[chart[v] for v in replay] == frame+[chart[v] for v in c]
                checks['panel_replays'] += 1
                assert score(txt) == max((sum(1 for _ in g) for k,g in it.groupby(
                    txt, lambda x: x.isalpha() or x == ' ') if k), default=0)
            row.append(list(map(score, texts)))
            if not case:
                outputs[str(arm)] = texts
            elif max(row[-1]) > best:
                best = max(row[-1])
                outputs['N'] = texts
                winner = (case, arm)
        scores.append(row)
    maxima = [max(map(max, row)) for row in scores]
    assert len(set(map(tuple, list(outputs.values())[:-1]))) == 12
    path = TMP/'read.txt'
    path.write_text(''.join(f'[{k}]\n'+'\n'.join(v)+'\n' for k,v in outputs.items()))
    summary = dict(menu=MENU, lengths=shapes, checks=checks, eye=scores[0], null_winner=winner,
                   max_counts=Counter(maxima[1:]), tail100=sum(x>=maxima[0] for x in maxima),
                   sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
                   seconds=time.monotonic()-before)
    print(summary)
    (OUT/'trial.json').write_text(json.dumps(dict(summary, maxima=maxima,
        arm_scores=[list(map(max,row)) for row in scores]), indent=1)+'\n')


if __name__ == '__main__':
    main()
