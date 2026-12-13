"""Reproduce the development tables from compact receipts."""
from collections import Counter
import json
from pathlib import Path
out=Path(__file__).resolve().parents[3]/'results/work/W608'
def get(tag):
    return json.loads((out/(tag+'.json')).read_text())

def census(data):
    for i in range(4):
        rows=data['rows'][64*i:64*i+64]
        print(i,Counter(tuple(r['support']) for r in rows),Counter(r['wrong'] for r in rows))
        for arm in range(3):
            values=[(r['errors'][arm][k],bin(r['masks'][arm][k]).count('1'))
                    for j,r in enumerate(rows) for k in range(64) if k!=j]
            print(arm,'alias sets',sum(len(r['aliases'][arm]) for r in rows),
                  'nearest',min(values)[0],'max matched',max(v for _,v in values),
                  'matched panels',sum(v for _,v in values))
        inject=[r['errors'][2][j] for j,r in enumerate(rows)]
        print('injected',min(inject),max(inject),'correct except site',inject.count(1))

def spread(data):
    for w in range(5,13):
        g=[q for b in data['records'] for q in b['records'] if q['w']==w]
        h=[sum(q['hist'][j] for q in g) for j in range(136)]
        print(w,sum(h),h[1],sum(h[:21]),max(q['best'] for q in g),
              *(sum(q[k] for q in g) for k in ('full','tail','revive')))

def wire(data):
    records=sum(data['records'],[])
    print('excluded',sum((Counter(r['excluded']) for r in records),Counter()))
    for name in ['interior1','interior2','boundary1','boundary2']:
        groups=[r['groups'][name] for r in records]
        a=sum((Counter(g) for g in groups),Counter())
        a['max']=max(g['max'] for g in groups)
        print(name,a)
    for w in range(5,13):
        groups=[g for r in records if r['w']==w for g in r['groups'].values()]
        print(w,max(g['max'] for g in groups),sum(g['within20'] for g in groups),sum(g['legal'] for g in groups))

def trails(data):
    print(data['tiny_positive'],sum(sum(q['nodes']) for r in data['rows'] for q in r['panels']))
    for i in range(4):
        rs=[r for r in data['rows'] if r['case']==i]
        print(i,len(rs),sum(not r['summary'] for r in rs))
        for a in range(2):
            s=[r['summary'][a] for r in rs if r['summary']]
            if s:print(a,len(s),sum(q['eligible']>0 for q in s),max(q['total'] for q in s),
                       max(q['maximum'] for q in s),sum('output' in q for q in s))

def risk(data):
    for r in data['records']:
        print(r['lang'],r['start'],r['heads'],len(r['failures']))
        print([[z[k] for k in ('tail_wins','ties','over20','unsupported','aliases')] for z in r['hist']])
        print([(ex['rep'],ex['conditional_errors'],ex['errors']) for x in r['examples'] for ex in x.values()])

def stress(data):
    for r in data['records']:
        print(r['lang'],r['start'],r['d'],r['target'],len(r['examples']),
              [(s['key'],s['offer'],s['errors']) for s in r['examples'][-1:]])

def bound(data):
    for b in data['records']:
        r=b['records']
        print(b['name'],b['windows'],len(r),max(s['total'] for s in r),max(p[0] for s in r for p in s['points']),
              sum(s['total']>=-2000 for s in r))

def sensitivity(data):
    def group(k):return (k[0],k[1]%k[0])
    rows=data['rows']
    print('wire changes',min(r['distance'] for r in rows),max(r['distance'] for r in rows))
    test=[r for r in rows if r.get('offer')]
    print('supported',sum(r['supported'] for r in rows),'selected',len(test),
          'group changes',sum(group(r['offer'])!=group(r['key']) for r in test),
          'pair changes',sum(r['offer'][:2]!=r['key'][:2] for r in test),
          'head errors',sum(r['offer'][2]!=r['key'][2] for r in test))
    print('over20 oracle / selection',sum(r['oracle']>20 for r in test),sum(r['errors']>20 for r in test),
          'max',max(r['errors'] for r in test))
    print('differences',Counter(r['errors']-r['oracle'] for r in test))
sensitivity1=sensitivity2=sensitivity
fast=trails

if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        data=get(name)
        print(name,data['cpu'],data.get('native',0))
        globals()[name](data)
