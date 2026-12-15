"""Combine registered receipts, check coverage, and inventory W804-only artifacts."""
import json
from collections import Counter
import hashlib
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root=here.parents[2]
out=root/'results/work/W804'
gen=root/'generated/work_W804'
files=('practice repeated main literal robust offset distance refine spacing compact verify '
       'finish omit proofs check_proofs terminal depth bundle').split()


def load(name):
    return json.loads((out/(name+'.json')).read_text())


def sha(p):
    data=p.read_bytes()
    return dict(size=len(data),sha256=hashlib.sha256(data).hexdigest())


def costs():
    costs={}
    for cohort in ('eyes','nulls'):
        costs[cohort]={}
        for route in ('search','replay'):
            total=load('main')['cpu'][cohort]['common']
            total+=load('distance')[cohort]+load('compact')[cohort]
            total+=load('verify')['cpu' if cohort=='eyes' else cohort]
            for name in ('offset','spacing','robust','refine','finish','omit'):
                item=load(name)[cohort]
                total+=item['common']+item[route]
            if cohort=='eyes':
                total+=load('proofs')['common']+load('proofs')[route]
                if route=='replay':
                    total+=load('check_proofs')['cpu']
            assert total<(1500 if cohort=='eyes' else 600)
            costs[cohort][route]=total
    return costs


def summaries():
    main=load('main')
    assert len(main['splits'])==36
    assert len(main['packets'])==17
    for v in main['packets'].values():
        assert len(v['rows'])==12 and not v['complete']
        assert all(z['F'] in ('edge','reset') and z['S'] in ('H','reset') for z in v['rows'])
    assert len(load('compact')['packets']['eyes']['observations'])==9
    assert len(load('compact')['packets']['eyes']['rotation'])==23
    assert load('omit')['eyes']['counts']==dict(core=104,proof=4)
    for name in ('practice','repeated'):
        assert len(load(name)['cases'])==36
    first=load('spacing')['eyes']['packets']['eyes']
    assert sum(first['first'].values())==88414
    assert len(first['survivors'])==73
    extra=load('finish')['eyes']['cases']
    assert all(r['F']=='proof' and r['nodes']==r['checked'] for r in extra)
    assert len(extra)==sum(r['F']=='UNKNOWN' for r in first['survivors'])
    assert all(r['F'] in ('UNKNOWN','proof') for r in first['survivors'])
    report=load('check_proofs')
    assert report['damaged_rejected'] and report['tested']==88560
    assert report['locally_possible']==146 and len(report['cases'])==81
    nodes=Counter()
    for rec in report['cases']:
        nodes[rec['test'][0]]+=rec['nodes']
    trees=[r for name in load('proofs')['files'] for r in load(name)]
    assert len(trees)==81
    for test,info in zip(trees,report['cases']):
        assert test['test']==info['test']
        assert test['tree'].count(',')+test['tree'].count('.')==info['nodes']
    changes={(group['cid'],group['mode'],row['panel']):row
             for group in load('bundle')['packets'] for row in group['cases']}
    profiles={}
    for q in range(8,-1,-1):
        cases=[r for r in load('depth')['cases'] if r['others']==q]
        assert len({(z['cid'],z['mode']) for z in cases})==len(cases)
        for x in cases:
            alt=changes.pop((x['cid'],x['mode'],x['panel']),None)
            if alt:
                assert not x['complete'] and x['size']==alt['previous']<=alt['size']
                x.update(complete=alt['complete'],size=alt['size'])
        assert all(30<=r['fixed']<=r['size']<=82 for r in cases)
        profiles[str(q)]=dict(trials=len(cases),exact=sum(r['complete'] for r in cases),
                         single=sum(r['complete'] and r['size']==30 for r in cases),
                         full=sum(r['size']==82 for r in cases),
                         outside=sum(r['size']>r['fixed'] for r in cases),
                         unchanged=sum(r['size']==r['fixed'] and r['complete'] for r in cases))
    assert not changes
    return dict(proof_nodes=nodes,terminals=profiles)


if __name__=='__main__':
    assert __debug__
    data=dict(cpu=costs(),**summaries())
    print(json.dumps(data,indent=2))
    names=files+load('proofs')['files']
    data['results']={k:sha(out/(k+'.json')) for k in names}
    generated=('anchor count fast joint print_anchor print_fast rows in/deck.json in/messages.json '
               'in/trigrams.csv in/kalevala_english_pg5186.txt in/kalevala_finnish_pg7000.txt').split()
    if '--manifest' in sys.argv:
        data['generated']={name:sha(gen/name) for name in generated}
        (out/'audit.json').write_text(json.dumps(data,indent=1)+'\n')
    else:
        saved=load('audit')
        assert all(saved[k]==v for k,v in data.items())
    sizes=[(out/(k+'.json')).stat().st_size for k in names+['audit']]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),sum(sizes),max(sizes))
