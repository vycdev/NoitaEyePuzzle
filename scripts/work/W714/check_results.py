"""Read-only W714 receipt check. No Eye data, generated files or native build needed."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT/'results/work/W714'
NAMES = ('inputs controls full restricted audit frontier certify local expanded spacing '
         'edits cursor rename two third splice bounds uneven cross power alias').split()


def read(name):
    raw = (RESULTS/(name+'.json')).read_bytes()
    assert len(raw) < 1<<20
    return json.loads(raw),len(raw)


def main():
    data,total = {},0
    for name in NAMES:
        data[name],n = read(name)
        total += n
    assert total < 5<<20
    full = data['full']
    restricted = data['restricted']
    keys = set(full['eyes'])
    assert len(keys)==24 and set(restricted['eyes'])==keys
    assert not full['caps'] and not restricted['caps']
    assert restricted['maxima']==[0]*200 and restricted['p']==1
    assert restricted['scores']=={'observed_0':24,'comparison_0':4776}
    assert data['controls']['plants']['same']==24
    for report in (full,restricted):
        assert report['maxima'][0]==max(r['score'] for r in report['eyes'].values())
        for name,r in report['eyes'].items():
            assert not r['cap'] and not r['joins'] and not any(r['pairs'])
            assert r['visits']==sum(t['visits'] for t in r['local'])
            for t,n in zip(r['local'],(24,20)):
                assert len(t['paths'])==n+1 and t['paths'][0]==1
                assert sum(t['paths'][1:])==t['visits']
                assert t['offset_paths'][0]==(512 if report is restricted else data['inputs'][name[-2:]]['starts'])
                assert t['offset_paths'][-1]==t['hits']
                assert t['last']==max(i for i,v in enumerate(t['paths']) if v)
    assert sum(r['local'][0]['starts'] for r in full['eyes'].values())==0
    assert sum(r['local'][1]['starts'] for r in full['eyes'].values())==38
    assert max(r['local'][0]['last'] for r in full['eyes'].values())==21
    for form in ('head','plus'):
        packets=data['local'][form]['packets']
        assert len(packets)==200 and not any(a[6] or a[7] for a in packets)
        for k,pos in [('max_length',1),('offsets',2)]:
            observed = data['local'][form][k]
            assert observed['eye']==packets[0][pos]
            assert observed['inclusive']==sum(a[pos]>=observed['eye'] for a in packets)/200
    cursor = data['cursor']
    assert cursor['overlap']==24 and all(e[0]==0 for e in cursor['completion'].values())
    assert cursor['files']['cursor0.txt']==cursor['files']['cursor1.txt']
    assert cursor['counts']['cells']==(83+84)*83*16
    assert cursor['counts']['both']==11 and not cursor['counts']['joined_paths']
    assert not cursor['counts']['caps']
    assert len(data['expanded']['joins'])==192
    assert all(not r['cap'] and not any(r['pairs']) for r in data['expanded']['joins'].values())
    for name in ('frontier','certify','spacing','rename','edits','two','cross','splice','bounds','uneven','third'):
        counts = data[name]['cells']
        assert len(counts)==24*{'uneven':2,'third':3}.get(name,1)
        for r in counts.values():
            assert not r.get('cap') and r.get('visits',0)<=50_000_000
            joins=r.get('joins',0)
            assert (max(joins) if isinstance(joins,list) else joins)<=2_000_000
    for k in keys:
        first=data['frontier']['cells'][k]
        second=data['certify']['cells'][k]
        assert (first['joint'],first['E1_with_20'])==(second['t'],second['f'])
        assert first['E4_paths_20_64'][0]==full['eyes'][k]['local'][1]['hits']
        assert not any(first['E4_paths_20_64'][2:])
        spaced=data['spacing']['cells'][k]
        assert not spaced['fixed'][-1] and not spaced['free'][-1]
        assert data['rename']['cells'][k]['renamed']!=0
        assert all(not data['third']['cells'][k+'-'+mode]['base'] for mode in ('two','idle','third'))
        assert not data['edits']['cells'][k]['joined']
        assert not data['two']['cells'][k]['found']
        assert not data['cross']['cells'][k]['weaker_support']
        assert data['cross']['cells'][k]['visits']==data['two']['cells'][k]['visits']
        assert not data['splice']['cells'][k]['joined']
        limits = data['bounds']['cells'][k]
        assert data['splice']['cells'][k]['histories']==limits['n']==sum(limits['edits'])
        assert limits['min_distance']>=7 and limits['min_pieces']>=5
        for side in ('E1','E4'):
            uneven=data['uneven']['cells'][k+'-'+side]
            assert not uneven['found'] and not uneven['joins']
            one=data['edits']['cells'][k][side]
            two=data['two']['cells'][k][side]
            assert uneven['input']==one[1]==two[0]+two[1]+two[3]
    for lang in ('EN','FI'):
        assert max(data['frontier']['cells'][k]['joint'] for k in keys if k.endswith(lang))==(13 if lang=='EN' else 12)
    controls=data['power']['controls']
    assert len(controls)==6
    for r in controls:
        if r['outside']:
            assert r['full']==64 and r['maximum']==0
        else:
            assert r['maximum']==64 and r['nulls']=={'0':199} and r['pass']
            assert r['p']==(1+r['nulls'].get('64',0))/200
    assert [r['cells']['64'] for r in controls if not r['outside']]==[1,1,1,2]
    assert data['alias']['FI']==[210,299] and data['alias']['EN']==[dict(offsets=[244,333],literal=True)]
    print(f'{len(data)} receipts, {total} bytes. W714 counts, caps and thresholds agree.')


if __name__=='__main__':
    main()
