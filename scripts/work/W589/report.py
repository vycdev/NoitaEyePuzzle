"""Recompute the aggregate synthetic counts and paired differences from receipts."""
from pathlib import Path
import json
from statistics import mean
import sys
OUT=Path('results/work/W589')

def get(name,lang):
    return json.loads((OUT/(name+'_'+lang+'.json')).read_text())

def verse(lang):
    data=get('verse',lang)
    print(lang,data['seconds'])
    for mode in ['cycle','iid']:
        shared,broken=zip(*(case[mode] for case in data['rows']))
        for samples in [shared,broken]:
            means=[mean(s[field] for s in samples) for field in ['obs','alias','alias_mean']]
            n=mean(s['means'][0] for s in samples)
            vals=[means[0],n,means[1],means[2],means[0]-n-means[1]+means[2]]
            joint=[]
            for j in [1,2]:
                pairs=[sorted([s['counts'][0],s['counts'][j]]) for s in samples]
                joint.append(sum(a<=5 and b<=10 for a,b in pairs))
            print(mode,'shared' if samples is shared else 'twin',*[round(v,3) for v in vals],joint,
                  sum(s['oracle']<=10 for s in samples))
        for field in ['obs','alias']:
            delta=[a[field]-b[field] for a,b in zip(shared,broken)]
            print(field,round(mean(delta),3),sum(x>0 for x in delta),delta.count(0))

def pairs(lang):
    data=get('pairs',lang)
    print(lang,data['seconds'])
    for i,d in enumerate(data['summary']):
        vs=d['view']
        def pct(k): return '-' if d[k] is None else round(d[k]*100,2)
        print(d['slot'],vs,pct('precision'),pct('baseline'),pct('recall'),d['raw'],d['ref'],
              [[round(100*t,2) for t in d[k][1:]] for k in ('vsN','vsSame')] if vs%4==2 else '')

def repeated(lang):
    data=get('repeated',lang)
    print(lang,data['seconds'])
    for mode in ['cycle','iid']:
        for t in range(2):
            rows=[r[mode][t] for r in data['rows']]
            for field,k in [('NP',1),('NQ',2)]:
                for r in rows:
                    flat=[v for u in r['counts'] for v in [u[0],u[k]]]
                    order=sorted(flat)
                    failed=[a for a,b in zip(order,[2,3,5,10]) if a>b]
                    assert [max(flat[j:j+2])<min(failed,default=201) for j in (0,2)]==r[field]
            for j in (0,1):
                print(mode,t,j,[sum(r['counts'][j][k]<=10 for r in rows) for k in range(3)],
                      [sum(r[z][j] for r in rows) for z in ['NP','NQ']])

def check_decision(r):
    for field,k in [('NP',1),('NQ',2)]:
        counts=r['counts']
        a,b=sorted([counts[0][0],counts[0][k]])
        tests=[v for u in counts[1:] for v in [u[0],u[k]]]
        failed=[n for n,limit in zip(sorted(tests),[2,3,5,10]) if n>limit]
        assert [a<=5 and b<=10]+[max(tests[j:j+2])<min(failed,default=201)
                                   for j in (0,2)]==r[field]

def unique(lang):
    data=get('unique',lang)
    rows=data['rows']
    assert len(rows)==128
    for r in rows: check_decision(r)
    print(lang,data['seconds'],data['min_starts'],data['test_types'],
          min(t['types'] for t in rows),max(t['types'] for t in rows))
    for j in range(3):
        print(mean(t['obs'][j] for t in rows),mean(t['means'][j][0] for t in rows),
              [sum(t[z][j] for t in rows) for z in ['NP','NQ']])

def scale(lang):
    data=get('scale',lang)
    assert len(data['rows'])==48
    print(lang,data['seconds'])
    for mode in ['cycle','iid']:
        for k in [0,1]:
            for t in [0,1]:
                rows=[r[mode][k][t] for r in data['rows']]
                for r in rows: check_decision(r)
                gaps=[mean(r['obs'][j]-r['N'][j] for r in rows) for j in [0,3]]
                print(mode,8 if k else 1,'twin' if t else 'shared',
                      [list(map(sum,zip(*(r[z] for r in rows)))) for z in ['NP','NQ']],
                      [round(v,3) for v in [*gaps,gaps[0]-gaps[1]]])

if __name__=='__main__':
    funcs={f.__name__:f for f in [verse,pairs,repeated,unique,scale]}
    for lang in sys.argv[2:]: funcs[sys.argv[1]](lang)
