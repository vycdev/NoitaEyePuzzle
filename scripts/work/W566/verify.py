"""Audit the compact receipts without resampling or importing the analysis modules."""
import csv
import json
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean

out=Path('results/work/W566')
note=Path('notes/work/WORK_W566.md').read_text()
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
path=Path('data/derived/trigrams.csv')
atlas=Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
def load(tag):
    return json.loads((out/(tag+'.json')).read_text())

def convolve(rows):
    counts=[1]
    for h in rows:
        nxt=[0]*(len(counts)+len(h)-1)
        for i,k in enumerate(counts):
            for j,v in enumerate(h): nxt[i+j]+=k*v
        counts=nxt
    return counts

def holm(a,b,breadth):
    return breadth>=5 and 40*min(a,b)<=1 and 20*max(a,b)<=1

def stats(item):
    return holm(item['low']['p'],item['N']['p'],item['breadth'])

w={p:[] for p in names}
for r in csv.DictReader(path.open()):
    if int(r['index']):
        name=r['message'][0].upper()+r['message'][-1]
        assert int(r['index'])==len(w[name])+1
        w[name].append(int(r['digits_base5'],5))
assert sum(map(len,w.values()))==1027 and len(set(sum(w.values(),[])))==83
a=json.loads(atlas.read_text())['rows']
eye=load('eye')
exact=load('exact')
windows=0
for j,p in enumerate(names):
    wire=w[p]
    mask=[True]*24+[False]*(len(wire)-24)
    for row in a:
        if p in row['bodies']:
            left,right=row['coordinates'][row['bodies'].index(p)]
            mask[left:right]=[True]*(right-left)
    counts=Counter(wire)
    bits=''.join('x' if mask[i] else ('1' if counts[v]==1 else '0') for i,v in enumerate(wire))
    spans=[[m.start(),len(m.group())] for m in re.finditer('1+',bits)]
    score=len(re.findall('(?=11)',bits))
    assert spans==eye['runs'][j] and score==eye['obs'][j]
    windows+=sum('x' not in bits[i:i+d] for d in range(2,25) for i in range(len(bits)-d+1))
    for arm,k in [('N',len(wire)),('low',3)]:
        row=eye[arm]['panels'][j]
        assert row['move']==sum(not mask[i] and counts[v]<=k for i,v in enumerate(wire))
        assert row['marks']==list(counts.values()).count(1)
    line=next(x for x in note.splitlines() if x.startswith('| '+p+' |'))
    cells=[x.strip() for x in line.split('|')[1:-1]]
    assert cells[1]==f"{row['marks']}/{bits.count('1')}"
    assert cells[2]=='/'.join(str(eye[f]['panels'][j]['move']) for f in ('N','low'))
    assert int(cells[3])==score and list(map(int,cells[-1].split(',')))==[v for k,v in spans]
    for idx,arm in enumerate(['N','low']):
        assert abs(float(cells[4+idx].replace('−','-'))-(score-eye[arm]['panels'][j]['scoreSum']/999))<.0005
assert windows==load('local')['windows']
assert sum(eye['obs'])==eye['total']==25 and not stats(eye)
ps=[]
for arm in ('N','low'):
    hist={int(k):v for k,v in eye[arm]['hist'].items()}
    assert sum(hist.values())==999
    assert (1+sum(v for k,v in hist.items() if k>=25))/1000==eye[arm]['p']
    h=convolve([p['hist'] for p in exact[arm]['panels']])
    assert h==exact[arm]['hist'] and sum(h[25:])/sum(h)==exact[arm]['p']
    ps.append([Fraction(sum(h[s:]),sum(h)) for s in range(100)])
assert next(s for s,(x,y) in enumerate(zip(*ps)) if holm(x,y,5))==exact['cut']
for tag in ('controls','gaps','atlas','local_controls'):
    d=load(tag)
    for t in d['trials']:
        for k in ('pos','neg'):
            a=t[k]
            if tag=='local_controls':
                assert a['call']==(max(a['low']['p'],a['N']['p'])<=.0125)
            else:
                assert a['call']==stats(a)
    assert d['calls']==[sum(t[k]['call'] for t in d['trials']) for k in ('pos','neg')]
    assert d['calls'][0]>=18 and d['calls'][1]<=2
for lang in ['EN','FI']:
    d=load('natural_'+lang)
    for r in d['rows']:
        for obs,b,n,l,called in r[3:6]:
            assert holm(Fraction(n,200),Fraction(l,200),b)==bool(called)
    assert d['summary']['calls']==[sum(r[k][4] for r in d['rows']) for k in [3,4,5]]
    for cohort in ('natural','fresh'):
        q=load('split_'+lang+'_'+cohort)
        assert len(q['rows'])==1024
        if cohort=='natural': assert q['digest']==d['summary']['digest']
        for k,entry in enumerate(q['summary'][:3]):
            assert abs(mean(r[0][k]-r[1][k]/199 for r in q['rows'])-entry['delta'])<1e-12
data=[load('selective_'+f)['records'] for f in ('N','low')]
def decision(i,k):
    x,y=[d[i][k] for d in data]
    assert x['score']==y['score']
    return holm(x['p'],y['p'],x['breadth'])
calls=[sum(decision(i,k) for i in range(24)) for k in ('pos','neg')]
assert calls[0]>=18 and calls[1]<=2 and not decision(-1,'eye')
for d in data:
    r=d[-1]['eye']
    assert (1+sum(n for k,n in r['hist'].items() if int(k)>=25))/1000==r['p']
    assert sum(r['sums'])/999==r['mean']
catalogues=[load('catalogue_'+arm) for arm in ('N','low')]
local_calls=[]
for tag in ['pos','neg']:
    hits=0
    for a,b in zip(*(d['records'] for d in catalogues)):
        assert a['loc']==b['loc'] and a[tag]['best']==b[tag]['best']
        assert a[tag]['obs']==b[tag]['obs']
        hits+=max(a[tag]['p'],b[tag]['p'])<=.0125
    local_calls.append(hits)
for d in catalogues:
    assert d['eye']['obs']==eye['obs'] and d['eye']['best'][1:]==load('local')['best'][1:]
print('catalogue scan controls',local_calls)
files=list(out.glob('*.json'))
sizes=[p.stat().st_size for p in files]
assert max(sizes)<2**20 and sum(sizes)<5*2**20
print('passed',len(files),sum(sizes),max(sizes),calls)
