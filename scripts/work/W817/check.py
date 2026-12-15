"""Audit compact W817 receipts without reading messages or running another screen."""
import json
import math
from pathlib import Path
from collections import Counter

root=Path('results/work/W817')


def read(name):
    return json.loads((root/(name+'.json')).read_text())


def total(receipt):
    return sum(receipt.values())


def audit():
    sizes=[p.stat().st_size for p in root.iterdir() if p.is_file()]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    meta=read('inputs')
    starts={int(a):v['starts'] for a,v in meta['books'].items()}
    assert starts=={27:145983,30:71536}
    primary=read('screen')
    expected={'eyes'}|{name+str(j) for name in ['head','labels'] for j in range(8)}
    assert set(primary)==expected
    for tag,obj in primary.items():
        seen=set()
        for row in obj['cells']:
            a=row['a']
            key=(a,row['frame'],row['stop'])
            assert key not in seen
            seen.add(key)
            assert row['pairs']==starts[a]**2==row['failed_equations']==row['failed_before_safety']
            assert row['before_join']==total(row['joint'])==0
            remaining=[starts[a]]*2
            for stage in row['tiers']:
                for j,q in enumerate(stage):
                    assert remaining[j]==q['incoming']==total(q['A'])==total(q['B'])
                    remaining[j]=q['out']
                    assert q['A'].get('-1',0)==q['B'].get('-1',0)
                    assert q['A'].get('0',0)==q['B'].get('0',0)==remaining[j]
            assert remaining==[0,0]
        assert len(seen)==12
    cells=primary['eyes']['cells']
    pairs=sum(c['pairs'] for c in cells)
    fixed=sum(c['pairs'] for c in cells if any(c['fixed']))
    assert (pairs,fixed)==(158570613510,52856871170)
    for name in ['wide','block12','block16']:
        group=read(name)['packets']
        assert set(group)==expected
        for tag,obj in group.items():
            assert len(obj['rows'])==12
            for r in obj['rows']:
                if name=='wide':
                    assert r['spaces'][-1]==r['bare'][-1]==[0,0]
                    if tag=='eyes':
                        assert r['joint40']['linear']==total(r['joint40'])
                        for x in r['original']:
                            assert x['multiplicity'] and x['first_empty']['out']==0
                            assert x['first_empty']['n']==1+x['max']
                else:
                    for all_places,maximal,candidates,hits,count in r['counts']:
                        assert all_places>=maximal>=candidates>=hits==count==0
    assert sum(r['joint40']['linear'] for r in read('wide')['packets']['eyes']['rows'])==4
    practice=read('practice')
    assert len(practice['full']['value'])==48
    assert all(1<=x[2] and x[3]>0 for x in practice['full']['value'])
    for row in practice['forks']['value']:
        assert row['median41']==41 and total(row['hist'])==2000
        assert row['by4']==sum(v for k,v in row['hist'].items() if int(k)<=4)
    simple=read('simple')
    assert len(simple['rows'])==24 and simple['positive']==96
    assert all(c[0]==0 for _,_,_,panel,c in simple['rows'] if panel=='east4')
    assert sum(c[0] for _,_,_,_,c in simple['rows'])==1
    broad=read('orbit')
    exact=read('howell')
    q=read('crt')['factors']
    assert math.lcm(*q)==math.prod(q)==math.lcm(*range(1,84))
    assert len(exact['cells'])==4 and exact['plants']==48
    sums=Counter()
    for c in exact['cells']:
        old=next(r for r in broad['cells'] if r['scope']=='full' and
                 r['a']==c['a'] and r['frame']==c['frame'])['local'][1]
        assert c['prior']==old['codes']
        assert c['n']==119-c['frame'] and total(c['prior'])==c['total']
        assert c['prior']['0']==total(c['crt'])
        assert c['crt']['0']==total(c['component'])==c['first_miss']['0']
        assert c['out']==0 and total(c['first_miss'])==c['first_miss']['0']
        assert c['methods']=={'collision':sum((84-int(h))*v for h,v in c['component'].items())}
        sums.update(total=c['total'],integer=c['total']-c['prior']['0'],
                    crt=c['prior']['0']-c['crt']['0'],per_size=c['crt']['0'],
                    identities=c['methods']['collision'])
    assert sums['total']==434998 and sums['identities']==47646
    assert read('commute')['pairs']==48
    for a,r in read('sensitivity')['rows'].items():
        assert len(r)==12
        for label,codes in r.items():
            assert total(codes)==2000
            if label.startswith(('true_','renamed_')):
                assert codes=={'no_proof':2000}
    print('Primary pairs',pairs,'fixed',fixed)
    print('Full E4',dict(sums))
    print('Result files',len(sizes),'total bytes',sum(sizes),'max',max(sizes))


if __name__=='__main__':
    audit()
