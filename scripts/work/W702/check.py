"""Final consistency checks, sizes and hashes for W702 only."""
from hashlib import sha256
import json
from pathlib import Path

from screen import BULK, CELLS, INC, OUT, holm, write

SRC=Path('scripts/work/W702')
FILES=['audit','calibration','eyes','replay','conditional','rejection','inclusive',
       'conditioned','cuts_eyes','width_summary','charge_summary','proof_check']
FILES += [f'{prefix}_{i}' for prefix in ['selector','dose','cuts'] for i in range(4)]
FILES += [f'{prefix}_{b}' for prefix in ['width','charge','width_proof','profile_proof'] for b in ('D','D9')]
SOURCES=['acceptance','archive','charge','check','conditional','conditioned','dose','phase',
         'replay','screen','selector','verify_proofs','width']
NATIVE=['conditioned','phase','spectrum','triples']


def meta(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=sha256(data).hexdigest())


def check_adjustment(rows,k):
    for row,p in zip(rows,holm([r['p'] for r in rows])):
        assert abs(row[k]-p)<1e-12


def main():
    data={name:json.loads((OUT/(name+'.json')).read_text()) for name in FILES}
    e=data['eyes']['settings']
    b=data['inclusive']['settings']
    f=data['conditioned']['settings']
    c=data['cuts_eyes']['settings']
    assert len(e)==8 and e.keys()==b.keys()==f.keys()==c.keys()
    assert data['replay']['synthetic_pair_vectors']==256000
    assert data['replay']['observed_and_null_pair_vectors']==40004
    assert data['cuts_eyes']['partitions']==664
    assert sum(data['eyes']['lengths'])==802
    for name,r in e.items():
        cell=name.split('_',1)[1]
        assert r['qualified'] and not r['credit_D']
        n=r['total']['n']
        assert n==sum(r['pairs'])==c[name]['counts'][0]==b[name]['buckets'][3]
        assert len(r['matching'])<3 and r['total']['holm8']==1
        assert [x['n'] for x in r['delete_one']]==(n-INC@r['pairs']).tolist()
        assert r['drop_panel']['n']==min(x['n'] for x in r['delete_one'])
        assert r['drop_pair']['n']==n-max(r['pairs'])
        assert r['total']['p']==(1+r['total']['gt']+r['total']['eq'])/10000
        assert sum(b[name]['buckets'])==b[name]['total']==f[name]['fixed']['observed']
        assert b[name]['buckets'][0]==15
        assert c[name]['maxima']['n']==sum(c[name]['pairs'])==max(c[name]['counts'])
        assert not c[name]['passes'] and c[name]['qualified']
        cuts=data['conditional']['by_cell'][cell]
        assert sum(x['n'] for x in cuts['cuts'])==data['conditional']['eligible']
        assert len(cuts['hits'][name.split('_')[0]])==n
    check_adjustment([r['total'] for r in e.values()],'holm8')
    check_adjustment([r[k] for r in b.values() for k in ('heads','order')],'holm16')
    check_adjustment([r['maxima'] for r in c.values()],'holm8')
    check_adjustment([r[k] for r in f.values() for k in ('fixed','trails')],'holm16')
    check_adjustment([r['heads'] for r in f.values()],'holm8')
    assert sum(r['order']['holm16']<=.01 for r in b.values())==5
    assert all(r['heads']['holm16']>.01 for r in b.values())
    assert all(r[k]['holm16']==1 for r in f.values() for k in ('fixed','trails'))
    for i,cell in enumerate(CELLS):
        tag='%s_%s'%cell
        cal=data['calibration'][tag]
        assert cal['flags']==[32,0] and len(cal['packets'])==32
        assert all(r['plant']['p']==.001 and r['control']['p']>.0025 for r in cal['packets'])
        cut=data[f'cuts_{i}']
        assert cut['flags']==[64,0] and len(cut['rows'])==64
        assert all(r[3]<=.0025 and r[8]>.0025 for r in cut['rows'])
        assert all((u-v)%83==cut['reverse_aliases'][0] for v,u in enumerate(cut['reverse_aliases']))
        sel=data[f'selector_{i}']['result']
        for policy,arm in sel.items():
            n=0 if policy=='favorite' else 128
            assert arm['flags']==[sum(row[j]<=.0025 for row in arm['data']) for j in range(4,10)]
            assert arm['flags'][:2]==[n,n] and arm['flags'][4]==128
        for rows in zip(*[v['data'] for v in sel.values()]):
            assert len({sum(r[:4]) for r in rows})==1
        dose=data[f'dose_{i}']
        for k,r in dose['results'].items():
            assert len(r['data'])==128 and r['restarts']==0
            assert all(x[2]<=min(int(k),x[3]) for x in r['data'])
            for offset,counts in zip([3,8],r['flags']):
                assert counts==[sum(x[offset+2]<=.0025 for x in r['data']),
                                sum(x[offset+3] for x in r['data']),
                                sum(x[offset+4] for x in r['data'])]
    check_adjustment(data['width_summary']['tests'],'holm40')
    check_adjustment(data['charge_summary']['settings'],'holm28')
    for test in data['width_summary']['tests']:
        assert (test['holm40']<=.01)==(test['h']<=(8 if test['a']==27 else 6))
    for test in data['charge_summary']['settings']:
        if test['profile']:
            assert test['final']==data['proof_check'][test['b']]['profile_upper'][str(test['a'])]
    for p,s in data['audit']['sha256'].items():
        assert meta(Path(p))['sha256']==s
    files=[OUT/(stem+'.json') for stem in FILES]
    files += [SRC/(name+'.py') for name in SOURCES]
    files += [SRC/(name+'.cpp') for name in NATIVE]
    files += [BULK/(name+'.so') for name in NATIVE]
    write('manifest.json',{str(p):meta(p) for p in files})
    sizes=[(OUT/(name+'.json')).stat().st_size for name in FILES+['manifest']]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print('Checks passed. Files, total bytes, largest bytes:',len(sizes),sum(sizes),max(sizes))


if __name__=='__main__':
    main()
