"""Cross-check compact W782 receipts. No search, inputs or generated files required."""
from collections import Counter
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[3] / 'results/work/W782'
IDS = [6,7,12,13,20,21,22,23,38,39,46,47]
N = 2**20
total = 0


def read(name):
    global total
    data = (OUT/(name+'.json')).read_bytes()
    assert len(data)<N
    total += len(data)
    return json.loads(data)


def screens():
    data = read('screen')
    assert (data['length'],data['all'],data['words'])==(539802,539739,71536)
    assert len(data['rows'])==204 and data['distinct_table_traces']==202
    assert data['cpu']<1500
    f = read('frontier')
    assert len(f['rows'])==202 and f['controls']==96 and f['cpu']<1500
    lookup = {(r['tag'],r['cid']):r for r in f['rows']}
    branch = Counter()
    for r in data['rows']:
        cid,tag = r['cid'],r['tag']
        if not r['events']:
            assert tag=='R6' and cid in (6,12) and (tag,cid) not in lookup
            continue
        failure = next((t+1+2*(cid%2) for t,_,k in r['events'] if not k),0)
        branch[tag[0],failure] += 1
        g = lookup[tag,cid]
        check_main(r,g)
        if tag=='eyes':
            maxima = [[next(t for t,x in enumerate(curve) if x[j]==0)
                       for j in (1,0)] for curve in r['prefixAW']]
            print(cid,maxima,[[g[key][arm]['n'] for key in ('words','all')] for arm in 'SF'])
    assert branch['e',0]==12 and branch['H',0]==34 and branch['R',0]==37
    print('split and initial support',branch)
    print('frontier indexed',[(sum(r['indexed'].get(a,0) for r in f['rows']),
                               max(r['indexed'].get(a,0) for r in f['rows'])) for a in 'SF'])
    cond = read('conditional')
    assert len(cond['rows'])==192 and cond['cpu']<1500
    maxima = {}
    for r in cond['rows']:
        assert all(k for _,_,k in r['events'])
        check_main(r['main'],r['frontier'])
        tag = r['mode']
        maxima[tag] = max(maxima.get(tag,0),r['frontier']['all']['F']['n'])
    print('conditional all/F',maxima)


def check_main(r,g):
    for curve in r['prefixAW']:
        assert curve[-1]==[0,0] and all(x>=y>=0 for x,y in curve)
        assert all(a[0]>=b[0] and a[1]>=b[1] for a,b in zip(curve,curve[1:]))
    for arm in 'SF':
        for stage in r[arm]:
            assert stage['singles']==[[0,0],[0,0]] and stage['pairs']==[0,0]
        assert g['indexed'].get(arm,0)<=2000000
        assert g['words'][arm]['n']<=g['all'][arm]['n']
        for k in ('words','all'):
            best = g[k][arm]
            assert best['count']<=best['separate']<=best['reset']
            assert best['n']<=g[k]['F']['n']


def independent():
    c = read('controls')
    assert len(c['plants'])==48 and all(x['join_only_conflict'] for x in c['plants'])
    assert all(sum(x.values())==2400 for x in c['tiny']['pairs'].values())
    assert c['tiny']['graph_total']==117649
    y = read('forks')
    assert len(y['rows'])==48 and y['reps']==2000
    for lang in ('EN27','FI30'):
        for arm in 'SF':
            group = [r for r in y['rows'] if r['lang']==lang and r['arm']==arm]
            assert len(group)==12
            for r in group:
                for i,z in enumerate(r['k']):
                    assert z['median']==i+2 and z['censored']==0
                    assert sum(z['histogram'].values())==2000
                    assert sum(v for j,v in z['histogram'].items() if int(j)<=4)==z['fast']
            print('fork',lang,arm,[sum(x['k'][i]['fast'] for x in group) for i in range(4)])
    b,p,u = read('bounds'),read('pieces'),read('cover')
    assert len(b['rows'])==len(p['rows'])==404
    assert max(b['scalar_cpu'],b['bitset_cpu'],p['scalar_cpu'],p['bitset_cpu'],
               u['cpp_cpu'],u['python_cpu'])<1500
    for key in ('east1','east4'):
        assert len(u['eyes'][key]['raw_c'])==u['eyes'][key]['size']
        print('cover',key,u['eyes'][key])
    for h in range(3):
        for k in range(3):
            mins = {}
            for x,z in zip(b['rows'][::2],b['rows'][1::2]):
                name=x['tag']
                assert name==z['tag'] and x['cid']==z['cid'] and (x['panel'],z['panel'])==(0,6)
                mins[name] = min(mins.get(name,1000),x['HLP'][h][k]+z['HLP'][h][k])
            print('edit',h,k,mins.pop('eyes'),min(mins.values()),max(mins.values()))
    for k in range(3):
        longest,parts = {},{}
        for x,z in zip(p['rows'][::2],p['rows'][1::2]):
            name=x['tag']
            assert name==z['tag'] and x['cid']==z['cid'] and (x['panel'],z['panel'])==(0,6)
            longest[name]=max(longest.get(name,0),x['longest'][k],z['longest'][k])
            parts[name]=min(parts.get(name,1000),sum((a['parts'][k] or 1000) for a in (x,z)))
        print('pieces',k,longest.pop('eyes'),min(longest.values()),max(longest.values()),parts['eyes'])


def sensitivity():
    p,l = read('power'),read('locate')
    assert len(p['rows'])==len(l['rows'])==384 and max(p['cpu'],l['cpu'])<1500
    for a,b in zip(p['rows'],l['rows']):
        assert all(a[k]==b[k] for k in ('cid','arm','rep'))
        assert a['stages'][2]['altered'] and a['stages'][2]['status']!='ok'
        for mode in 'SF':
            for key in ('swap','plant'):
                vals=b[key][mode]
                assert len(vals)==3
                assert all(x>=y>=z and z in (0,1) for x,y,z in vals)
                assert vals[0][0]>=vals[1][0]>=vals[2][0]
                if key=='swap':
                    assert vals[-1]==[0,0,0]
                elif mode=='F' or mode==a['arm']:
                    assert vals[-1][1:]==[1,1]
    for mode in 'SF':
        for t in range(3):
            z = [(r['stages'][t],s['plant'][mode][t],s['factors'][t])
                 for r,s in zip(p['rows'],l['rows']) if r['arm']==mode]
            def plus(fn):
                return sum(fn(x,y,g) for x,y,g in z)
            assert len(z)==192
            print('power',mode,t,plus(lambda x,y,g:x['fixed']),plus(lambda x,y,g:x['observed']),
                  plus(lambda x,y,g:x['fixed']==x['observed']),
                  plus(lambda x,y,g:x['fixed']==x['observed'] and g==[1,1]),
                  plus(lambda x,y,g:x['status']!='ok'),plus(lambda x,y,g:x['altered']),
                  plus(lambda x,y,g:y[0]==1),plus(lambda x,y,g:y[1]==1))


def errors():
    for a in 'SF':
        d = read('digit_'+a)
        assert d['cpu']<1500 and len(d['rows'])==192 and max(d['by_cell'].values())<=2000000
        print('changed-rank joins',a,sum(d['by_cell'].values()),'CPU',d['cpu'])
        for t,n in enumerate((20,40,64)):
            counts = Counter()
            for group in ('equal','different'):
                subtotal=Counter()
                for r in d['rows']:
                    subtotal.update(r['stages'][t][group])
                counts.update(subtotal)
                print(a,n,group,subtotal)
            assert sum(counts.values())==192*29*(n-1)
            assert (counts['single_no'] if a=='F' else counts['same_order'])==0
            print(a,n,'total',counts)


if __name__=='__main__':
    screens()
    independent()
    sensitivity()
    errors()
    assert total<5*N
    print('W782 compact result bytes',total)
