"""Independent reconstruction from the committed keys and word offsets."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import groupby,cycle
import json
from math import comb
from pathlib import Path
import random
import re
import unicodedata
from time import perf_counter

ROOT = Path('results/work/W459')
names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def layout():
    # Project to lengths and row-pair indices only.
    lengths = {b:list(map(len,d['rows'])) for b,d in
               json.loads(Path('data/derived/messages.json').read_text())['messages'].items()}
    rows = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            assert len(rows[record['message']]) == int(record['index'])
            rows[record['message']].append(int(record['row_pair']))
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    body, free, triples, starts = [], [], [], []
    for b in names:
        key = ('east' if b[0]=='E' else 'west')+b[1]
        sizes = lengths[key]
        groups = [len(list(g)) for _,g in groupby(rows[key])]
        assert [x*3 for x in groups] == [sum(sizes[i:i+2]) for i in range(0,len(sizes),2)]
        n = len(rows[key])-1
        body.append(n)
        atlas_ranges = [interval for r in atlas['rows'] for label,interval in
                        zip(r['bodies'],r['coordinates']) if label == b]
        keep = [i for i in range(24,n) if all(i<a or i>=z for a,z in atlas_ranges)]
        free.append(keep)
        triples.append([y for x,y,z in zip(keep,keep[1:],keep[2:]) if x+2==z])
        starts.append([i for i in keep if rows[key][i]!=rows[key][i+1]])
    from screen import L, FREE, MID, START
    assert (body,free,triples,starts) == (L,FREE,MID,START)
    return body,free,triples,starts


def read(lang,stats):
    en = lang == 'EN'
    book = 'english_pg5186' if en else 'finnish_pg7000'
    lines = Path('data/reference_texts/kalevala_'+book+'.txt').read_text('utf-8-sig').splitlines()
    runs, skip = [], False
    for line in lines:
        if re.fullmatch('RUNE [IVXL]+[.]' if en else ' +\\w+ runo',line):
            runs.append([])
            skip = en
        elif runs and line.strip():
            if line=='GLOSSARY' or line.startswith('*** END OF'):
                break
            if skip:
                skip = False
                continue
            for w in re.findall(r'[^\W\d_]+',line.lower()):
                runs[-1].append(''.join(c if not en and c in 'äö' else
                                unicodedata.normalize('NFKD',c)[0] for c in w))
    groups = [sum(runs[:16],[]),sum(runs[16:],[])]
    pattern = re.compile(r'(?<=.)([^aeiou'+('' if en else 'yäö')+r'])\1(?=.)')
    for ws,key in zip(groups,['dev','test']):
        assert Counter(c for w in ws for c in pattern.findall(w))==stats[key]
    assert list(map(len,groups))==stats['words']
    return groups[1],pattern


def rebuild(meta, sizes):
    for lang,group in meta.items():
        words,pat = read(lang,group['stats'])
        top = group['stats']['top']
        for j,t in enumerate(group['trials']):
            for arm,key in zip('DOA',t['keys']):
                rings = {c:cycle(p) for c,p in key.items()}
                assert sorted(sum(key.values(),[]))==list(range(83))
                rows = []
                for off,n in zip(t['offsets'],sizes):
                    def replace(m):
                        c = m[1]
                        if arm=='O':
                            return c
                        return c.upper() if arm=='D' and c in top else m[0]
                    s = ''.join(pat.sub(replace,w) for w in words[off:off+n])[:n]
                    row = [next(rings[c]) for c in s]
                    assert len(row)==n and row[0]!=66 and all(a!=b for a,b in zip(row,row[1:]))
                    rows.append(row)
                counts = Counter(sum(rows,[]))
                assert len(counts)==83 and [counts[x] for x in t['reserved']]==t['counts']
                yield lang+str(j),arm,rows,t['reserved']


def replay(rows,allowed,tr,starts):
    bases = [Counter(),Counter()]
    pairs = defaultdict(list)
    for j in range(6):
        a = rows[j]
        for i in tr[j]:
            bases[0][a[i-1]] += 1
            bases[1][a[i+1]] += 1
            if a[i] in allowed:
                pairs[a[i]].append((a[i-1],a[i+1]))
    scores = []
    for c,obs in pairs.items():
        n = len(obs)
        if n<4:
            continue
        take = []
        gain = 0
        for base,seq in zip(bases,zip(*obs)):
            freq = Counter(seq)
            best = [x for x,_ in sorted(freq.items(),key=lambda p:(-p[1],p[0]))[:2]]
            take.append(best)
            gain += sum(freq[x]*341-n*base[x] for x in best)
        scores.append((-Fraction(gain,n),c,take+[n]))
    chosen = {c:t for _,c,t in sorted(scores)[:5]}
    seen,held,hits = set(),Counter(),0
    totals = [Counter(),Counter()]
    for j in range(6,9):
        for i in tr[j]:
            c = rows[j][i]
            for k,idx in enumerate((i-1,i+1)):
                x = rows[j][idx]
                totals[k][x] += 1
                if c in chosen and x in chosen[c][k]:
                    hits += 1
            if c in chosen:
                seen.add(j)
                held[c] += 1
    delta = hits*70-sum(n*totals[k][x] for c,n in held.items()
                        for k in (0,1) for x in chosen[c][k])
    bad = sum(rows[j][i] in chosen for j in range(6,9) for i in starts[j])
    score = max(delta,0) if len(seen)>=2 and bad==0 else 0
    return dict(chosen=chosen,score=score,held=held,hits=hits,excess=delta,
                exposed=len(seen),starts=bad,candidate=len(scores))


def chance(n):
    def two(k):
        # Remove placements with held support empty or in just one panel.
        return comb(686,k)-sum(comb(616+h,k) for h in (39,14,17))+2*comb(616,k)
    return sum(comb(341,t)*two(n-t) for t in range(4,n+1))/comb(1027,n)


if __name__ == '__main__':
    start = perf_counter()
    sizes,keep,tr,starts = layout()
    meta = json.loads((ROOT/'plants.json').read_text())
    results = json.loads((ROOT/'screen.json').read_text())
    report = dict(uniform={i:chance(i) for i in range(4,21)}, geometry=[
        [n,len(k),len(t),st] for n,k,t,st in zip(sizes,keep,tr,starts)])
    for idx,(name,arm,rows,res) in enumerate(rebuild(meta,sizes)):
        ref = results[name][arm]
        allowed = {c for c,n in Counter(sum(rows,[])).items() if n<=12}
        rng = random.Random(459000+idx)
        rank = pos = 0
        for b in range(1000):
            if b:
                for a,cells in zip(rows,keep):
                    for i in range(len(cells)-1,0,-1):
                        x,y = cells[i],cells[rng.randrange(i+1)]
                        a[x],a[y] = a[y],a[x]
            ev = replay(rows,allowed,tr,starts)
            if not b:
                for key,val in json.loads(json.dumps(ev)).items():
                    assert val==ref[key], (name,arm,key,val,ref[key])
                if arm=='D':
                    train = Counter(rows[j][i] for j in range(6) for i in tr[j])
                    assert [train[c] for c in res]==ref['train']
                    for mode,pool in [('qualified',{c for c in res if c in allowed and train[c]>=4}),
                                      ('all',set(res))]:
                        exposed = sum(any(rows[j][i] in pool for i in tr[j]) for j in range(6,9))
                        z = report.setdefault(name[:2]+mode, Counter())
                        z['labels']+=len(pool)
                        z['packets']+=bool(pool)
                        z['two']+=exposed>=2
            rank += ev['score']>=ref['score']
            pos += bool(b and ev['score'])
        assert (rank,pos)==(ref['rank'],ref['null_positive'])
    report.update(replayed=idx+1)
    print(report,perf_counter()-start)
    (ROOT/'audit.json').write_text(json.dumps(report))
