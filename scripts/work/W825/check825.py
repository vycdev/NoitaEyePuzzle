"""Small, standard-library-only verification of the committed counts.
Run --manifest after rebuilding to record the generated artifacts.
"""
import csv
from collections import Counter
import hashlib
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'results/work/W825'
TMP = ROOT/'generated/work_W825'
CELLS = ('EN50','EN100','FI50','FI100')
CORE = [[4,63],[6,72],[7,75],[8,73]]
REF = [c-11 for p,c in CORE]
ARMS = ('related','free','unmodified','shared','edited')


def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def check_eye():
    eye = read('eye')
    names = ['east3','east4','west4','east5']
    raw = {}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            raw[r['message'],int(r['index'])] = int(r['digits_base5'],5)
    assert len(raw)==1036
    cols = [[raw[n,c+j] for j in range(-1,28)] for n,(p,c) in zip(names,CORE)]
    assert [[i for i,x in enumerate(r[1:]) if x==r[0]] for r in cols]==eye['boundary']['links']
    assert len({tuple(row[1:].index(x) for x in row[1:]) for row in cols})==1
    assert eye['scan']==[[18,12,4,1],[[CORE,28,255,0,147,4095,2048]]]
    assert [(list(dict(w).values()),s) for w,p,s in eye['starts'] if s]==[(REF,78)]
    assert len(eye['comparisons'])==16 and all(k==78 and e for _,_,k,e in eye['comparisons'])
    assert eye['frontiers']['39']['minimal']==[[2,2,2,1]]


def paired(rows,ref,x,y,key,limit):
    ix = ref['fields'].index(key)
    names = ref.get('arms',ref.get('order'))
    a,b = names.index(x),names.index(y)
    d = Counter(''.join(str(row[i]>>ix&1) for i in (a,b)) for row in rows)
    n = d['01']+d['10']
    # Count both tails directly, avoiding double counting when the tails touch.
    num = sum(comb(n,j) for j in range(n+1) if abs(n-2*j)>=abs(d['01']-d['10']))
    return d,num/(1<<n),num*limit<=1<<n


def primary():
    a,b = read('route0'),read('route1')
    assert a['cells']==b['cells'] and a['books']==b['books']
    assert max(a['timing']['cpu'],b['timing']['cpu'])<1800
    check = read('audit')
    assert check['verdict']=='TOOL' and set(check['cells'])==set(CELLS)
    total = Counter()
    for label in CELLS:
        trials = read(label)
        assert len(trials)==1000
        counts = {arm:Counter() for arm in ARMS}
        for v in trials:
            assert len(v)==5
            for arm,(n,det) in zip(ARMS,v):
                assert n[3]==len(det)
                one,two,long = (any(m[j] for m in det) for j in (3,4,6))
                e = two and not one
                same = fixed = er = False
                for loc,width,possible,cheap,full,available,g in det:
                    assert width>=28 and not (cheap&~full or full&~possible or g&~available)
                    assert available<4096 and possible<256
                    shifts = {c-y for (p,c),(q,y) in zip(loc,CORE)}
                    if list(dict(loc))==list(dict(CORE)) and len(shifts)==1:
                        same |= bool(full)
                        fixed |= any([c-j for p,c in loc]==REF for j in range(12) if g>>j&1)
                        er |= bool(g)
                counts[arm].update(n=1,selected=bool(det),one=one,two=two,hard=e,hard_aligned=e and same,
                    any39=long,hard39=e and long,hard39_aligned=e and er,hard39_window=e and fixed,
                    exact=any(m[0]==CORE for m in det))
        for arm,c in counts.items():
            assert all(a['cells'][label][arm][k]==v for k,v in c.items())
            total.update(c)
        d = counts['free']['hard']
        assert d>=100 and all(counts[k]['hard']==0 for k in ARMS if k!='free')
        assert check['cells'][label]['test']['p']==2**(1-d)<=.0025
    assert total['n']==20000 and total['hard']==491 and total['hard39']==62
    print('Primary counts',dict(total))


def followups():
    cross,dist,far = map(read,('cross','distance','bounded'))
    for label in CELLS:
        for data in (cross,dist,far):
            cell = data['cells'][label]
            assert len(cell['flags'])==(4000 if data is far else 1000)
            for i,k in enumerate(data.get('arms',data.get('order'))):
                for j,f in enumerate(data['fields']):
                    assert sum(row[i]>>j&1 for row in cell['flags'])==cell['stats'][str(k)][f]
        c = cross['cells'][label]
        for j in (0,1):
            d,p,ok = paired(c['flags'],cross,str(j)+'RF',str(j)+'FR','hard',800)
            assert c['tests'][j]['counts']==d and c['tests'][j]['test']['p']==p and ok
        c = dist['cells'][label]
        d,p,ok = paired(c['flags'],dist,2,'free','hard',400)
        assert c['pairs']==d and c['test']['p']==p and ok and c['low']
        c = far['cells'][label]
        d,p,ok = paired(c['flags'],far,'RF','FF','hit',400)
        assert c['pairs']==d and c['test']['p']==p and c['passes']==(ok and d['10']>d['01'])
        pressure = read('pressure'+label)
        expected = [(i,j) for i,row in enumerate(c['flags']) for j,x in enumerate(row)
                    if x>>far['fields'].index('hit')&1]
        assert [(i,j) for i,j,z in pressure['rows']]==expected[:len(pressure['rows'])]
        if pressure['complete']:
            assert len(expected)==len(pressure['rows'])
        for j,name in enumerate(far['arms']):
            rows = [z for i,k,z in pressure['rows'] if k==j]
            stats = pressure['counts'][name]
            assert (len(rows),sum(x>0 for x in rows),rows.count(8))==(stats['n'],stats['seven'],stats['exact'])
    opts = read('masks')['allowed5']
    actual = [[m for m in v if m.bit_count()==2] if i<3 else v for i,v in enumerate(opts)]
    # Independently check all 102 equality patterns by constrained intersections.
    from itertools import product
    count = 0
    for a,b,c in product(*actual[:3]):
        def triangle(r,s,t):
            return ((r|s)&~t)==(r&s&~t) and not t&~(r|s)
        for d in actual[3]:
            if triangle(a,b,d):
                for e in actual[4]:
                    if triangle(a,c,e):
                        count+=sum(triangle(b,c,f) and triangle(d,e,f) for f in actual[5])
    assert count==read('joint')['patterns']==102
    if (OUT/'far.json').exists():
        for label,record in read('far')['cells'].items():
            assert record==far['cells'][label]
    j = far['fields'].index('hit')
    assert [sum(v[i]>>j&1 for v in far['cells']['EN100']['flags'][:3000]) for i in range(2)]==[106,48]
    star = read('star')
    assert sum(star['radius'].values())==sum(star['panel'].values())==91233
    assert min(map(int,star['radius']))==min(map(int,star['panel']))==2
    assert not any(star['lengths'][str(i)]['compatible'] for i in range(5,11))
    comp = read('complete')
    assert comp['retained']==star['joint']==14
    assert comp['constructed']==10 and comp['distinct']==6
    assert sum(comp['controls'].values())==44
    assert all(v['patterns']==comp['constructed'] for v in comp['words'].values())
    factor = read('factor')
    resp = read('response')
    assert resp['python_replay']==4009
    assert len(resp['counts'])==len(factor['counts'])==star['joint']
    assert all(x==a and 0<=b<=y<=x for (x,y),(a,b) in zip(factor['counts'],resp['counts']))
    assert list(map(sum,zip(*factor['counts'])))==[4009,3899]
    assert list(map(sum,zip(*resp['counts'])))==[4009,1900]
    assert sum(y>0 for x,y in resp['counts'])==resp['verified']==comp['constructed']
    print('Follow-up count checks passed')


def receipt(p):
    data = p.read_bytes()
    return [len(data),hashlib.sha256(data).hexdigest()]


def manifest():
    # Only W825 scripts, exact input dependencies and our own generated files.
    other = {p for p in (ROOT/'scripts/work/W815').iterdir() if p.name in (
        'prepare.py','data815.py','cost.py','limits.py','vector.py','search.py','more.py',
        'charts.py','census.py','coincident.py','run.py','limits.cpp','vector.cpp',
        'census.cpp','four.cpp','extend.hpp','cycles.hpp')}
    for part,files in [('W811',['words.py']),('W780',['epochs.py','local.py','closure.py','audit.py']),
                       ('W799',['setup.py','base.py','detector.py','main.py','replay.py','scan.cpp',
                                'slide.cpp','flex.cpp','short.py','all.cpp'])]:
        other.update(HERE.parent/part/f for f in files)
    data = {}
    for p in sorted(other|set(HERE.glob('*.py'))|set(HERE.glob('*.cpp'))|
                    {p for p in TMP.rglob('*') if p.is_file()}):
        data[str(p.relative_to(ROOT))] = receipt(p)
    outputs = [*CELLS,'route0','route1','inputs','eye','audit','cross','endings','distance','masks',
               'bounded','joint','attain','extension','stages','star','same','complete','factor','response',*('pressure'+c for c in CELLS)]
    if (OUT/'far.json').exists():
        outputs.append('far')
    for k in outputs:
        path = OUT/(k+'.json')
        data[str(path.relative_to(ROOT))] = receipt(path)
    return data


def verify_files():
    files = read('manifest')
    for name,pin in files.items():
        if not name.startswith('generated/'):
            assert receipt(ROOT/name)==pin,name
    for name,pin in read('inputs')['inputs'].items():
        assert receipt(ROOT/name)==[pin['bytes'],pin['sha256']],name
    sizes = [pin[0] for name,pin in files.items() if name.startswith('results/work/W825/')]
    sizes.append((OUT/'manifest.json').stat().st_size)
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Result files, maximum bytes and total bytes',len(sizes),max(sizes),sum(sizes))


if __name__=='__main__':
    check_eye()
    primary()
    followups()
    if sys.argv[1:]==['--manifest']:
        (OUT/'manifest.json').write_text(json.dumps(manifest(),indent=1)+'\n')
    verify_files()
