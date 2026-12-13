"""Reproduce the W619 report tables. Pass section names, or none for all."""
import json,sys,math
from statistics import mean
from pathlib import Path
OUT=Path('results/work/W619')
MODES=('cycle','iid')
def read(kind,lang):
    return json.loads((OUT/((kind+'_' if kind else '')+lang+'.json')).read_text())

def pcs(r): return round(100*r,2)
def interval(n,d=64):
    p=n/d
    z=1.96
    delta=z*math.sqrt(p*(1-p)/d+z*z/(4*d*d))
    return [pcs((p+z*z/(2*d)+sign*delta)/(1+z*z/d)) for sign in (-1,1)]
def calls(rows):
    return sum(x[0]<10 for x in rows)
def arms(data,mode):
    return [x for x in data['rows'] if x['mode']==mode]
def primary(lang):
    data=read('',lang)
    literal=read('literal',lang)
    print(lang,data['seconds'],'literal',literal['seconds'])
    print('one-to-one',[(calls([x[k] for x in literal['rows']]),
            round(mean(x[k][2] for x in literal['rows'])/199,3)) for k in ('shared','changed')])
    n=sum(v*(v-1)//2 for v in data['seats'].values())
    for m in MODES:
        rows=arms(data,m)
        hits=sum(x['first'][0] for x in rows)
        p=hits/(34*len(rows))
        rates=[calls([x[k] for x in rows]) for k in ('shared','changed','twin')]
        print(m,rates,interval(rates[0]),hits,pcs(p),round(p*3403/n,2),
              'twin hits',sum(x['shuffled'][0] for x in rows))
        for k in ('shared','changed','twin'):
            a,b,c,d,e,f=map(mean,zip(*(x[k] for x in rows)))
            print(k,*[round(x,3) for x in (b,b-c/199,c/199,e/199,(c-e)/199,d,f)])
def replay(lang):
    data=read('replay',lang)
    print(lang,data['seconds'])
    for m in MODES:
        rows=arms(data,m)
        print(m,[sum(x[k]<50 for x in rows) for k in ('shared','changed','twin')])
def scale(lang):
    data=read('scale',lang)
    print(lang,data['seconds'])
    for m in MODES:
        rows=arms(data,m)
        print(m,'oracle',[calls([x['oracle'][j] for x in rows]) for j in ('1','4','8')])
        for n in ('1','4','8'):
            ranks=[x['sizes'][n] for x in rows]
            print(n,'train',pcs(mean(x['hits'] for x in ranks)/34),'twin',pcs(mean(x['twinHits'] for x in ranks)/34))
            for j in ('1','4','8'):
                print(j,[calls([x[k][j] for x in ranks]) for k in ('shared','changed','twin','same','diff')],
                      [round(mean(x[k][j][1] for x in ranks)/199,2) for k in ('same','diff')])
def ablation(lang):
    data=read('ablation',lang)
    print(lang,data['seconds'])
    for m in MODES:
        rows=arms(data,m)
        print(m,[[pcs(x) for x in v] for v in data['intervals'][m]])
        for k in ('residual','raw','expected'):
            print(k,pcs(mean(x[k][0] for x in rows)/34),pcs(mean(x[k][1] for x in rows)/34),
                  [sum(x[k][j]<10 for x in rows) for j in range(2,5)])
        for k in ('B','V'):
            print(k,[sum(col) for col in zip(*(x[k] for x in rows))],sum(x[k][0]>0 for x in rows))
        print(sorted([(round(v/(199*64),4),p,data['seen'][m][p])
          for p,v in data['contributions'][m].items() if p[0]!=p[1]],reverse=True)[:5])
def challenge(lang):
    from collections import Counter
    d=read('challenge',lang)
    print(lang,d['seconds'],'unique',calls([x['shared'] for x in d['unique']]),
          sum(x['repeats'] for x in d['unique']))
    for m in MODES:
        rows=arms(d,m)
        c=Counter(p for x in rows for p in x['letters'])
        print(m,[calls([x[k] for x in rows]) for k in ('shared','changed','twin','foil')],
              'hits',sum(x['hits'] for x in rows),'intersection',
              sum(n for p,n in c.items() if p[0]==p[1]),sum(c.values()),
              sum(bool(x['letters']) for x in rows),sorted(c.items(),key=lambda z:(-z[1],z[0]))[:3])
def split(lang):
    d=read('split',lang)
    print(lang,d['seconds'])
    for m in MODES:
        for k in ('shared','changed','twin'):
            a=[r[k] for r in arms(d,m)]
            print(m,k,calls(a),pcs(mean(x[2]+x[3] for x in a)/68),
                  sum(x[5] for x in a),sum(x[4] for x in a))
if __name__=='__main__':
    for s in sys.argv[1:] or ['primary','replay','scale','ablation','challenge','split']:
        for lang in ['EN','FI']: globals()[s](lang)
