"""Check compact receipts against generated logs, hash large local files."""
from pathlib import Path
import hashlib
import json
import sys

G=Path('generated/work_W754')
OUT=Path('results/work/W754')
S=Path('scripts/work/W754')
assert __debug__ and Path(__file__).resolve().parent==S.resolve()

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def check():
    names='controls primary rows phase erase7 two orbitA orbitB wideA wideB witness gaps period direct_control directA directB'.split()
    files=[OUT/(n+'.json') for n in names]
    data={n:json.loads(p.read_bytes()) for n,p in zip(names,files,strict=True)}
    pri=data['primary']
    for k,h in pri['files'].items():assert digest(Path(k))==h
    assert len(pri['cells'])==144
    total=0
    for v in pri['cells'].values():
        assert not v['join_cap'] and not v['join']['n']
        for side in ['E1','E4']:
            q=v[side]
            assert sum(q['depth'])==sum(q['fail_counts'])==q['n']
            assert q['tiers'][0]==sum(q['depth'][40:]) and q['max']<64
            total+=q['n']
    assert len(data['witness']['certificates'])==31
    assert total==data['phase']['skip0_decisions']==31321872
    assert sum(r[0] for k,r in data['phase']['results'].items() if ':J:' not in k)==0
    for r in data['rows']['rows'].values():
        assert r[4]==r[0]*r[1] and not (r[5] or r[2] or r[3])
    summed=[sum(v) for v in zip(*(s['sum'] for s in data['erase7']['results'].values()))]
    assert sum(summed[:3])==total and not sum(summed[3:])
    assert not any(v[3] for v in data['two']['counts'].values())
    for arm in ['orbit','wide']:
        a,b=[data[arm+m] for m in 'AB']
        assert not a['rc'] and not b['rc'] and a['input_sha256']==b['input_sha256']
        for obj in [a,b]:
            for block in obj['cases' if arm=='orbit' else 'results'].values():
                assert not any(v[-1] for v in block['stats'])
                if arm=='wide':assert block['count']==block['size']
    for v in data['gaps']['counts'].values():
        assert v[4]*v[10]==v[12] and v[13]==0
    for v in data['period']['cells'].values():
        assert v[2]*v[3]==v[4] and v[-1]==0
    for m in 'AB':
        hits=data['direct'+m]['records']
        assert all(int(v[-2])==0 for v in hits)
        exact=sum(r[5] for b in data['wide'+m]['results'].values() for r in b['stats'])
        assert sum(int(v[-3]) for v in hits if v[0]!='witness')==exact
    generated=[]
    if 'continuation' in data['wideB']:
        for tag in ('before','suffix'):
            path=G/('wideB.'+tag+'.log')
            assert digest(path)==data['wideB']['continuation'][tag+'_sha256']
            generated.append(path)
    for arm in ['primary','rows','phase','two','period','join_control','rows_control','phase_control']:
        if arm=='join_control':r=data['controls']['times']
        elif arm=='rows_control':r=data['rows']['controls']['runs']
        elif arm=='phase_control':r=data['phase']['controls']['runs']
        elif arm=='phase':r=data['phase']['times']
        else:r=data[arm]['runs']
        for m,expected in zip('AB',r,strict=True):
            f=G/(arm+m+'.bin')
            assert digest(f)==expected.get('sha256',expected.get('output_sha256'))
            generated.append(f)
    generated.extend(G/(arm+m+'.log') for arm in ('wide','orbit') for m in 'AB')
    generated.extend(G/name for name in 'scan rows phase erase two orbit gaps period direct'.split())
    sources=sorted(p for p in S.iterdir() if p.suffix in ('.cpp','.hpp','.py'))
    sources.extend(S.parent/path for path in ('W733/shared.py','W733/scatter.cpp','W733/scatter.hpp',
        'W709/w709lib.py','W720/w720lib.py','W721/w721lib.py','W735/w735lib.py'))
    manifest={str(f):dict(size=f.stat().st_size,sha256=digest(f)) for f in sources+files+generated}
    dest=OUT/'manifest.json'
    dest.write_text(json.dumps(manifest,indent=1)+'\n')
    sizes=[p.stat().st_size for p in files+[dest]]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print('All checks passed',len(sizes),'receipts, bytes',sum(sizes),'largest',max(sizes))
if __name__=='__main__':check()
