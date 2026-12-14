"""Cross-check compact receipts. All counts are integers, including aliased cells."""
from collections import Counter
import json
from pathlib import Path
import sys
import hashlib

ROOT=Path('results/work/W751')


def load(key):
    return json.loads((ROOT/(key+'.json')).read_text())


def both(name):
    a,b=load(name+'_a'),load(name+'_b')
    print(name,'cpu',a['cpu'],b['cpu'],'wall',a.get('wall'),b.get('wall'))
    return a,b


def main():
    a,b=both('primary')
    def unroll(rows):
        table={}
        for l,k,m,p,v,*r in rows:
            for j in range(81) if v=='*' else v:
                assert (l,k,m,j) not in table
                table[l,k,m,j]=r
        return table
    x=unroll(a['rows'])
    assert len(x)==15552 and x==unroll(b['rows'])
    assert a['kernels20']==b['kernels20']==652
    for lang in range(2):
        n=load('inputs')['books'][lang]['starts']
        c=[r for k,r in x.items() if k[0]==lang]
        assert all(r[1:4]==[0]*3 for r in c)
        print(lang,n,n*n*len(c),sum(r[0] for r in c),Counter(r[0] for r in c))
    a,b=both('cover')
    assert len(a['rows'])==len(b['rows'])==384
    for x,y in zip(a['rows'],b['rows']):
        assert x[:7]+x[9:12]+x[13:]==y[:7]+y[9:12]+y[13:]
        assert x[11]==0
    for data in (a,b):
        print('cover', [sum(r[i] for r in data['rows']) for i in range(6,12)],max(r[12] for r in data['rows']))
    for k in ('openings','anydeck'):
        a,b=both(k)
        assert a['rows']==b['rows'] and len(a['rows'])==16
    if 'early' in sys.argv:
        return
    a,b=both('boundary')
    assert len(a['tiers'])==len(b['tiers'])>=3
    for x,y in zip(a['tiers'],b['tiers']):
        assert x['n']==y['n'] and x['ranks']==y['ranks'] and x['groups']==y['groups']
        assert len(x['summary'])==len(y['summary'])==16
        for u,v in zip(x['summary'],y['summary']):
            assert u[:2]+u[3:]==v[:2]+v[3:]
        print('tier',x['n'],x['ranks'],x['groups'],
              'max',max(z[2] for z in x['summary']+y['summary']),
              [(sum(z[4] for z in x['summary'] if z[0]==l),sum(z[5] for z in x['summary'] if z[0]==l)) for l in range(2)])
    a,b=both('feedback')
    assert a['meta']==b['meta'] and len(a['meta'])==564
    assert len(a['rows'])==len(b['rows'])==32
    for u,v in zip(a['rows'],b['rows']):
        assert u[:4]==v[:4] and u[5]==v[5]
        assert len(u[4])==len(v[4])==564
        assert all(i[2:]==j[2:] for i,j in zip(u[4],v[4]))
    for d in (a,b):
        print('feedback',max(r[0] for x in d['rows'] for r in x[4]))
        for lag in (False,True):
            rows=[r for x in d['rows'] for r,m in zip(x[4],d['meta']) if bool(m[2])==lag]
            print(lag,len(rows),list(map(sum,zip(*rows))))
    a,b=both('window')
    assert len(a['groups'])==len(b['groups'])==2
    for u,v in zip(a['groups'],b['groups']):
        assert u['inside']==v['inside'] and u['plans']==v['plans']
        assert len(u['rows'])==len(v['rows'])==16
        for x,y in zip(u['rows'],v['rows']):
            assert x[:3]==y[:3] and x[3][2:]==y[3][2:] and x[-1]==y[-1]
        for d in (u,v):
            print('headers',d['plans'],list(map(sum,zip(*[r[3] for r in d['rows']]))),max(r[4] for r in d['rows']))
    a,b=both('separate')
    assert a['rows']==b['rows'] and len(a['rows'])==12
    print('independent',a['starts'],list(map(sum,zip(*[r[1:5] for r in a['rows']]))))
    for name in ('pinned','distance'):
        a,b=both(name)
        assert a['rows']==b['rows']
    assert [r['minimum'] for r in a['rows']]==[5,7,8,7,7,7,7,8,7,6,7,7]
    assert sum(r['counts'][j].get('11',0) for j in range(2,49) for r in a['rows'])==31
    defective=[(m,j,c['11']) for m,r in enumerate(a['rows']) for j,c in enumerate(r['counts']) if '11' in c]
    assert defective==[(0,29,3),(3,16,27),(11,18,1)]
    a,b=both('singular')
    assert len(a['rows'])==len(b['rows'])==96
    for x,y in zip(a['rows'],b['rows']):
        assert x[:4]==y[:4] and x[7:]==y[7:]
    for d in (a,b):
        print('singular',sum(r[4] for r in d['rows']),max(r[5] for r in d['rows']),
              max(r[6] for r in d['rows']),sum(r[7] for r in d['rows']))
    assert [r['hist'] for r in load('excess')['rows']]==[[[1,1,19,864]],[[1,1,19,2160]]]
    names=['inputs','excess','controls','opening_checks','opening_plants','feedback_checks','pinned_checks','witness']
    for name in ('primary','design','cover','openings','anydeck','boundary','feedback','window_checks','window','separate','pinned','distance','singular'):
        names.extend(name+'_'+r for r in 'ab')
    source=Path(__file__).parent
    paths=[ROOT/(n+'.json') for n in names]+sorted(source.glob('*.py'))+sorted(source.glob('*.cpp'))
    paths+=[Path('generated/work_W751')/(name+'.dylib') for name in ('index','packed','long','window','boundary','separate')]
    manifest={str(p.relative_to(Path.cwd()) if p.is_absolute() else p):
        [p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()] for p in paths}
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=1)+'\n')
    sizes=[(ROOT/(n+'.json')).stat().st_size for n in names+['manifest']]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))


if __name__=='__main__':
    main()
