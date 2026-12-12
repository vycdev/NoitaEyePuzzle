"""Compact hash inventory and final cross-checks for W514 artifacts."""
from plants import t,OUT,TMP,ROOT
from pathlib import Path
from math import comb

files=[f'{p}.npz' for p in range(511000,511480)]+[
    'physical','replay','subsets','intersections','joints.npy','law.npy',
    'train_counts.npz','test_counts.npz','train_nine.npy','test_nine.npy']
base=Path(__file__).parent
manifest=dict(generated={f:t.digest(TMP/f) for f in files},
              scripts={p.name:t.digest(p) for p in sorted(base.iterdir()) if p.is_file()})
for split in ('train','test'):
    get=lambda label:t.load(OUT/f'{split}_{label}.json')
    r=get('report')
    assert r['freeze']==t.digest(OUT/'freeze.json')
    assert r['oracle']==get('check')['oracle']
    assert r['D']==get('positive')['total']['D']==get('reliable')['D']
    assert get('reliable')['any_union']==get('subsets')['union']
    assert get('subsets')['by_size'][9]==t.load(OUT/'nines.json')[split]
    for v,z in zip(get('reliable')['profile'],get('subsets')['profile']):
        assert v['kills']==z['kills'] and len(v['largest'])==len(z['largest'])
    assert sum(x['D'] for x in get('menus')['records'])==r['D']
    for key,v in r['arms'].items():
        assert sum(v['first'])==240-v['truths']
        assert sum(v['gain_lost'])==v['truthful']-v['predicted']
        assert sum(v['lost_by_first'])==v['missed_D']
        assert v['nodes']['predicted']['p']==(1+sum(w>=v['predicted'] for w in get(key)['predicted'][1:200]))/200
assert t.load(OUT/'prior.json')['menu']==comb(6659,9)*512
assert t.load(OUT/'decimal.json')['intersections']<1e-10
assert t.load(OUT/'reverse.json')['records'][1]['loss']<.05
assert t.load(OUT/'threshold.json')[2]['lower']>.05
assert t.load(OUT/'benefit.json')['test']['test'][0]<t.load(OUT/'test_report.json')['D']*.9
one,two=[t.load(OUT/f'{name}.json') for name in ('nines','compact')]
for key in ('training_best','test_best','best_transfer_truth','best_transfer_kills'):
    assert one[key]['ids']==two[key]['ids']
    for split in ('train','test'):
        assert one[key][split]==two[key][split][::-1]
assert one['both']==two['both']==0
t.save(OUT/'manifest.json',manifest)
sizes=[p.stat().st_size for p in OUT.iterdir()]
assert max(sizes)<2**20 and sum(sizes)<5*2**20
print(len(files),sum(x[0] for x in manifest['generated'].values()),len(sizes),max(sizes),sum(sizes))
