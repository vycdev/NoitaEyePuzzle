"""Independent audit from base-5 CSV strings. No dependency on trial.py."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ' + ''.join(chr(i) for i in range(33,112) if not chr(i).isalpha() or chr(i).islower())
names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
labels = 'FM+ FM- FS+ FS- RM+ RM- RS+ RS-'.split()
out = Path('results/work/W546')


def wires():
    by_name = {s:[] for s in names}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            v = by_name[row['message']]
            assert len(v)==int(row['index'])
            v.append(int(row['digits_base5'],5))
    assert all(v[1]==66 for v in by_name.values())
    return [v[2:] for v in by_name.values()]


def positions(reverse):
    events = {}
    for p in range(1,82):
        events[p-1+(146*p-1)//81] = (0,p)
    for p in range(1,147):
        events[p-1+81*p//146] = (1,p)
    return [events[226-j if reverse else j] for j in range(227)]


def lookup(label):
    words = ['MUISTIINPANOT','LUONNOSKIRJA'][::1 if label[1]=='M' else -1]
    tables = []
    for i,p in positions(label[0]=='R'):
        d = (p+A.index(words[i][0]))*(1 if label[2]=='+' else -1)
        words[i] = words[i][1:]+words[i][0]
        tables.append((A*2)[d%83:d%83+83])
    return tables


def measure(packet,tables,keep=False):
    runs = []
    for table in tables:
        hi = 0
        texts = []
        for w in packet:
            n = 0
            if keep:
                texts.append(''.join(col[x] for col,x in zip(table,w)))
            for col,x in zip(table,w):
                c = col[x]
                if c.isalpha() or c==' ':
                    n+=1
                    if n>hi:
                        hi=n
                else:
                    n=0
        runs.append((hi,texts))
    return runs


def permute(r,source):
    a = source.copy()
    for i in range(len(a),1,-1):
        j = r.randrange(i)
        a[j],a[i-1] = a[i-1],a[j]
    return a


def draw(packet,arm,i):
    r = Random(int(sha256(('W546|%s|%d'%(arm,i)).encode()).hexdigest(),16))
    if arm=='chart':
        chart = permute(r,[j for j in range(83) if j!=66])
        chart.insert(66,66)
        assert sorted(chart)==list(range(83)) and chart[66]==66
        return [[chart[x] for x in w] for w in packet]
    sample = []
    for w in packet:
        while True:
            p = permute(r,w)
            if all(x!=y for x,y in zip([66]+p,p)):
                sample.append(p)
                break
    return sample


def run():
    start = perf_counter()
    a = json.loads((out/'trial.json').read_text())
    packet = wires()
    tables = list(map(lookup,labels))
    summary = {}
    for label,(n,texts) in zip(labels,measure(packet,tables,True)):
        assert a['outputs'][label]==texts and a['scores'][label][0]==n
        strict = max(map(len,''.join(c if c in A[:30] else '|' for c in '|'.join(texts)).split('|')))
        summary[label] = [strict,sum(not(c.isalpha() or c==' ') for t in texts for c in t)]
    threshold = max(v[0] for v in a['scores'].values())
    for arm,count in [('N',199),('chart',999)]:
        maxima = []
        for i in range(count):
            sample = draw(packet,arm,i)
            values = [n for n,_ in measure(sample,tables)]
            best = max(values)
            if not maxima or best>max(maxima):
                j = values.index(best)
                winner = [i,labels[j],best,measure(sample,[tables[j]],True)[0][1]]
            maxima.append(best)
        tail = (1+sum(v>=threshold for v in maxima))/(1+count)
        if arm=='N':
            assert maxima==a['maxima'] and tail==a['p']
            assert winner==a['strongest'][:2]+[a['strongest'][2][0],a['strongest'][3]]
        print(arm,Counter(maxima),tail)
    print(summary,winner[:3],perf_counter()-start,*winner[3],sep='\n')
    (out/'audit.json').write_text(json.dumps(dict(chart=maxima,tail=tail,strongest=winner,
        uppercase_max_and_nonletters=summary),ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    run()
