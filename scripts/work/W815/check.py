"""Small standalone reader for the W815 receipts and certificate.
Uses no detector, search implementation or generated code.
"""
from collections import Counter
import csv
import hashlib
import json
import argparse
from itertools import combinations
from pathlib import Path
import math

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'results/work/W815'
TMP=ROOT/'generated/work_W815'
CELLS=('EN50','EN100','FI50','FI100')
ARMS=('long','short','absent')


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def file(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def intact(raw,names,core):
    """Find every exact 28 by its equality pattern, then check both neighbors."""
    groups={}
    for p,name in enumerate(names):
        size=1+max(c for panel,c in raw if panel==name)
        for start in range(50,size-28+1):
            seq=[raw[name,i] for i in range(start,start+28)]
            pattern=tuple(seq.index(x) for x in seq)
            groups.setdefault(pattern,[]).append((p,start))
    matches=[list(q) for group in groups.values() for q in combinations(group,4)
             if len({p for p,c in q})==len({c for p,c in q})==4]
    assert matches==[list(map(tuple,core))]
    for side,expected in [(-1,[(15,),(),(),(27,)]),(28,[(7,),(18,22),(18,22),(13,)])]:
        signature=[tuple(i for i in range(28) if raw[names[p],c+i]==raw[names[p],c+side])
                   for p,c in core]
        # With distinct edit columns at least three would have to agree.
        assert signature==expected and max(Counter(signature).values())<3


def witness():
    doc=load('focus')['cases']['eyes']
    assert doc['maxima']==[40,40,39] and len(doc['alignments'])==1
    join=doc['alignments'][0]
    starts,cuts=join['result']['witnesses'][2]
    assert len(set(cuts))==4
    raw={}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            raw[x['message'],int(x['index'])]=int(x['digits_base5'],5)
    inv=[]
    for before,after in join['certificate']['maps']:
        assert sorted(before)==sorted(after)==list(range(83))
        a=list(before)
        steps=0
        # Put each requested image into place by exchanging it directly.
        for i,v in enumerate(after):
            if a[i]!=v:
                j=a.index(v)
                a[i],a[j]=a[j],a[i]
                steps+=1
        assert steps==2 and a==after
        inv.append([[m.index(x) for x in range(83)] for m in (before,after)])
    names=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
    assert doc['core']==join['loc']==[[4,63],[6,72],[7,75],[8,73]]
    assert all(p==q and 50<=c<=b and b+28<=c+39
               for (p,c),(q,b) in zip(starts,doc['core']))
    intact(raw,names,doc['core'])
    for j in range(39):
        col=[inv[r][int(j>cuts[r])][raw[names[p],c+j]] for r,(p,c) in enumerate(starts)]
        common,k=Counter(col).most_common(1)[0]
        assert [i for i,x in enumerate(col) if x!=common]==[r for r,c in enumerate(cuts) if c==j]
    data=load('census')['cases']['eyes']
    assert sum(data['40']['counts']['full'])==sum(data['41']['counts']['pair'])==0
    assert sum(data['39']['counts']['full'])==78
    assert data['35']['counts']['full']==[0,0,0,64,12495]
    assert load('global')['cases']['eyes']['maxima']==doc['maxima']
    a,b=load('overlap')['cases']['eyes']['E3_W4']
    assert len(a)==133 and len(b)==10
    assert {x for x,y in a}&{x for x,y in b}=={77}
    assert [y for x,y in a if x==77]==[98] and [y for x,y in b if x==77]==[67,68,102,103]
    return starts,cuts


def practice():
    source=load('practice')
    related=load('flanks')['cells']
    allcounts=Counter()
    for cell in CELLS:
        logs=load(cell)
        ref=source['cells'][cell]
        assert len(logs)==300 and ref['file']==file(OUT/(cell+'.json'))
        for i,line in enumerate(logs):
            index,loc,cuts=line[:3]
            assert i==index and len(set(cuts))==4 and min(cuts)>=0 and max(cuts)<35
            assert len(dict(loc))==len({v for p,v in loc})==4
            for menu,peak,delta,rows in line[3:]:
                assert len(rows)==menu[-1]
                assert peak==[max([w[2][j] for w in rows]+[0]) for j in range(3)]
                for v,width,m in rows:
                    assert width>=28 and m[0]>=m[1]>=m[2]
        for j,arm in enumerate(ARMS,3):
            info=ref['arms'][arm]
            for z,name in enumerate(('pair','joint','full')):
                values=[line[j][1][z] for line in logs]
                counts=info['detections'][name]
                assert Counter(map(str,values))==counts['hist']
                assert sum(v>=35 for v in values)==counts['ge35']
            assert related[cell][arm]['full']==counts['ge35']==load('limits')['cells'][cell][arm]['2']
            allcounts[arm]+=counts['ge35']
    assert allcounts==dict(long=287,short=835,absent=0)
    assert not any(source['rule'].values())
    return allcounts


def comparison():
    d=load('distinct')
    c=load('calibration')
    n=[]
    for cell in CELLS:
        lower=load('distinct_'+cell)
        upper=load('unselected_'+cell)
        n.append(len(upper))
        assert len(lower)==300 and len(upper)==c['cells'][cell]['n']
        for before,exact in zip(lower,upper):
            for (s35,s39),v in zip(before,exact):
                assert s35[1]<=v[2] and s35[2]<=v[3] and s39[1]<=v[5]
        for j,a in enumerate(ARMS):
            assert sum(v[j][0][1]>0 for v in lower)==d['cases'][cell]['arms'][a]['35']['any']
    assert len(set(n))==1
    cost=load('cost')
    assert cost['done']==4999
    for cell,stats in cost['cells'].items():
        paired=stats['paired']
        for arm in (*ARMS,'long39'):
            x=stats[arm]
            assert x['n']==4999 and x['hard']==x['full']-x['cheap'] and x['hard']>=x['longer']
        assert paired['short_only']+paired['both']==stats['short']['hard']
        assert paired['long_only']+paired['both']==stats['long']['hard']
        test=cost['tests'][cell]
        assert test['n']==paired['short_only']+paired['long_only']
        assert int(test['numerator'])==2*sum(math.comb(test['n'],i) for i in range(test['long_only']+1))
    fixed=load('fixed')['cells']
    assert set(fixed)==set(CELLS)
    grid=set()
    for cell,r in fixed.items():
        assert len(r['frequencies'])==78 and sum(n for cuts,n in r['frequencies'])==1999
        grid.update(tuple(cuts) for cuts,n in r['frequencies'])
        for arm,v in r['arms'].items():
            assert v['n']==1999 and v['hard']==v['full']-v['cheap']
            assert v['longer_exact']<=v['hard_exact']<=v['hard']
            assert v['longer_exact']<=v['longer']
    assert len(grid)==78
    bound=load('boundary')['cases']
    assert bound['40']['examples']==[]
    assert grid=={tuple(cuts) for w,cuts,x in bound['39']['examples']}
    assert all(w==[52,61,64,62] for w,cuts,x in bound['39']['examples'])
    assert [sorted(Counter(c+t for t in (cut[i] for cut in grid)).items()) for i,c in enumerate((52,61,64,62))]==[
        list(map(tuple,x)) for x in load('census')['cases']['eyes']['39']['edits']]
    v=load('vector')['results']
    assert set(v)=={'eyes','FI50_0','FI50_124'}
    assert all(len(rows)==5 for rows in v.values())
    for case,data in v.items():
        for width,z in data.items():
            assert z['min_total']==min(map(sum,z['minimal']))
            assert z['min_twos']==min(a.count(2) for a in z['minimal'])
    return n[0]


def manifest():
    names=('boundary calibration census conditional cost decks distinct faces factor fixed flanks focus global '
           'inputs limits matching obstruction overlap practice probe profiles shifts simultaneous single tests '
           'vector windows').split()
    names+=[prefix+c for c in CELLS for prefix in ('','distinct_','unselected_')]
    results={n:file(OUT/(n+'.json')) for n in names}
    for path,desc in load('inputs')['inputs'].items():
        assert file(ROOT/path)==desc
    scripts={p.name:file(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    scratch=['scan.so','slide.so','flex.so','four.so','all','wide.hpp','variants.hpp',
             'batch.hpp','different.hpp','vector_limits.hpp']
    scratch+=[x+'.so' for x in 'census global batch profiles distinct limits vector'.split()]
    scratch+=['src/'+Path(p).name for p in load('inputs')['inputs']
              if Path(p).parent.name not in ('W780','W799') and 'kalevala_' not in p]
    scratch+=['src/kal_en.txt','src/kal_fi.txt']
    generated={name:file(TMP/name) for name in sorted(scratch)}
    w799='results/work/W799/examples.json'
    m=OUT/'manifest.json'
    m.write_text(json.dumps(dict(results=results,scripts=scripts,local_generated=generated,earlier={w799:file(ROOT/w799)}),indent=1)+'\n')
    sizes=[v['bytes'] for v in results.values()]+[m.stat().st_size]
    assert sum(sizes)<5*1024**2 and max(sizes)<1024**2
    print('results',len(sizes),'total',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipts-only',action='store_true',
                        help='Check compact files and code without any local builds or writes.')
    args=parser.parse_args()
    print(witness())
    print(practice())
    print('unselected complete per cell',comparison())
    if args.receipts_only:
        saved=load('manifest')
        for target,section,suffix in [(OUT,'results','.json'),(HERE,'scripts','')]:
            for name,expected in saved[section].items():
                assert file(target/(name+suffix))==expected,name
        print('Compact results and scripts match manifest.')
    else:
        manifest()
