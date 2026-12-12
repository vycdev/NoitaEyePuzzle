"""Reconstruct W510 from the public verse, fork registration and seeds."""
import hashlib
import json
import random
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from statistics import mean, stdev
from math import isclose, sqrt

out = Path('results/work/W510')
tree = json.loads(Path('results/work/W424/registration.json').read_text())
lengths = tree['body_lengths']
fork = [[0]*9 for _ in lengths]
for a,b,d in tree['pair_depths']:
    fork[b][a] = d


def read_book(lang):
    english = lang == 'EN'
    file = 'english_pg5186' if english else 'finnish_pg7000'
    chapters = []
    skip = False
    for line in Path('data/reference_texts/kalevala_'+file+'.txt').read_text().splitlines():
        if re.fullmatch(r'RUNE [IVXL]+\.' if english else r' +[^ ]+ runo',line.rstrip()):
            chapters.append([])
            skip = english
        elif chapters and line.strip():
            if line.startswith(('EPILOGUE','*** END')):
                break
            if skip:
                assert line.isupper()
                skip = False
            elif line != 'BOOK II':
                chapters[-1].extend(x for x in unicodedata.normalize('NFC',line).upper() if x.isalpha())
    assert len(chapters)==50
    return [''.join(l) for l in chapters[16:]], Counter(c for l in chapters[:16] for c in l)


def plan(word, freq, even):
    counts = Counter(word)
    alphabet = sorted(counts)
    bank = {c:1+sum(counts[c]>t for t in (3,6,9,12)) for c in alphabet}
    if even:
        ranking = sorted(alphabet, key=freq.__getitem__, reverse=True)
        budget = min(83,sum(bank.values()))
        bank = {c:len(range(ranking.index(c),budget,len(ranking))) for c in alphabet}
    def cut(floors):
        high = max(bank[c] for c in alphabet if bank[c]>floors[c])
        c = next(c for c in alphabet if bank[c]==high and high>floors[c])
        bank[c] -= 1
    while sum(bank.values())>83:
        cut(dict.fromkeys(alphabet,1))
    needs = {c:2 if word.find(c+c)>=0 else 1 for c in alphabet}
    for c in alphabet:
        if bank[c]<needs[c]:
            if sum(bank.values())==83:
                cut(needs)
            bank[c] = 2
    return bank


def rerun(label,case,runes,freq,h,planner=None,packet_planner=None,natural=False):
    seed = int(hashlib.sha256(('W510|%s|%d'%(label,case)).encode()).hexdigest(),16)
    rnd = random.Random(seed)
    uniform = label.endswith('uniform')
    verse = '' if uniform or natural else runes[rnd.randrange(len(runes))]
    words = []
    packet = bytearray()
    profile = []
    for i,n in enumerate(lengths):
        if natural:
            text = rnd.choice(runes)
            k = rnd.randrange(len(text)+1-n)
            words.append(text[k:k+n])
        elif uniform:
            words.append('?'*n)
        else:
            d = max(fork[i])
            prefix = words[fork[i].index(d)][:d] if d else ''
            for _ in range(10000):
                k = rnd.randint(0,len(verse)-n)
                word = prefix+verse[k+d:k+n]
                if all(word[:t]==old[:t] and word[t]!=old[t] for old,t in zip(words,fork[i])):
                    words.append(word)
                    break
            assert len(words)==i+1
    if packet_planner:
        planner = packet_planner(words)
    for word in words:
        if uniform:
            budget = {'?':83}
        elif planner:
            budget = planner(word)
        else:
            budget = plan(word,freq,label.endswith('fixed'))
        shelf = []
        for c in sorted(budget):
            shelf.extend(c*budget[c])
        pools = {c:tuple(i for i,s in enumerate(shelf) if c==s) for c in budget}
        seq = []
        last = -1
        for c in word:
            pool = pools[c]
            if last in pool:
                k = pool.index(last)
                pool = pool[:k]+pool[k+1:]
            last = rnd.choice(pool)
            seq.append(last)
        names = list(range(83))
        for i in range(82,0,-1):
            j = rnd.randint(0,i)
            names[i], names[j] = names[j], names[i]
        start = names[seq[0]]
        hist = [0]*83
        for rank in seq:
            name = names[rank]
            val = 66 if name==start else start if name==66 else name
            packet.append(val)
            hist[val] += 1
        profile.append([83-hist.count(0),hist.count(1)])
    accepted = all(i in packet for i in range(83))
    if accepted or planner is None:
        h.update(packet)
    if accepted:
        return profile


def recompute(panel):
    def slope(y):
        pairs = [(lengths[i]-lengths[j],y[i]-y[j]) for i in range(9) for j in range(i)]
        return sum(a*b for a,b in pairs)/sum(a*a for a,b in pairs)
    return [fn(y) for fn in (mean,slope) for y in zip(*panel)]


def inspect(sample, stats):
    train = [group[:256] for group in sample]
    centers = [list(map(mean,zip(*group))) for group in train]
    sd = list(map(stdev,zip(*sum(train,[]))))
    assert centers == stats['centers'] and sd==stats['sd']
    within = [sqrt(mean(stdev(z)**2 for z in col)) for col in zip(*(zip(*g) for g in train))]
    results = {'within_sd':within}
    methods = {'all':(range(4),sd),'means':([0,1],sd),'slopes':([2,3],sd),'within':(range(4),within)}
    for mode,(indices,sigma) in methods.items():
        matrix = []
        labels = []
        for a,g in enumerate(sample):
            predicted = []
            own = []
            for x in g[256:]:
                score = [sum((x[k]-c[k])**2/sigma[k]**2 for k in indices) for c in centers]
                predicted.append(min(range(3),key=score.__getitem__))
                own.append(sqrt(score[a]))
            labels.append(predicted)
            if mode=='all':
                assert isclose(sorted(own)[243],stats['q95'][a])
            matrix.append([predicted.count(k) for k in range(3)])
        if mode=='all':
            assert matrix==stats['confusion']
            reference = labels
        results[mode] = matrix
        results[mode+'_fixes'] = [sum(x!=a and y==a for x,y in zip(xs,ys))
                                  for a,(xs,ys) in enumerate(zip(reference,labels))]
    return results,reference


def main():
    start = time.perf_counter()
    report = {}
    original = json.loads((out/'calibration.json').read_text())
    for lang in ('EN','FI'):
        runes,freq = read_book(lang)
        entry = original[lang]
        assert freq==entry['training'] and list(map(len,runes))==entry['lengths']
        target = json.loads((out/(lang+'.json')).read_text())
        matrices = []
        for arm,audit,records in zip(('scaled','fixed','uniform'),entry['audit'],target):
            h = hashlib.sha256()
            rows = []
            for case in range(audit['proposals']):
                row = rerun(lang+'-'+arm,case,runes,freq,h)
                if row:
                    rows.append(row)
            assert h.hexdigest()==audit['sha256'] and rows==records and len(rows)==512
            matrices.append(list(map(recompute,rows)))
        report[lang],labels = inspect(matrices,entry['stats'])
        # Compare individual decisions, not just totals.
        import screen
        stats, tails = screen.classify([list(map(screen.features,g)) for g in target])
        for a,group in enumerate(target):
            for row,decision in zip(group[256:],labels[a]):
                ds = [screen.distance(screen.features(row),c,stats['sd']) for c in stats['centers']]
                assert decision==ds.index(min(ds))
        print(lang,report[lang],flush=True)
    fixtures = [''.join(chr(65+i)*13 for i in range(17))+'ZZ',
                ''.join(chr(65+i)*10 for i in range(20))+'UVW'+'XX'+'YY'+'ZZ']
    for w in fixtures:
        for arm in ['scaled','fixed']:
            a = screen.allocate(w,freq,arm)
            assert a==screen.replay_allocation(w,freq,arm)
            assert a[0]==plan(w,freq,arm=='fixed') and sum(a[0].values())==83
            if arm=='scaled':
                assert a[2]>0
    report['seconds'] = time.perf_counter()-start
    (out/'replay.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    main()
