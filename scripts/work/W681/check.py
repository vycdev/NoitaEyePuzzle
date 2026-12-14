"""Small final cross-receipt checks and reproduction manifest."""
import hashlib
import json
import platform
import sys
import unicodedata
from pathlib import Path
import numpy as np
from common import OUT,P,A,S,N,OFF,read_pairs,both,nulls,u32digest,save
from imports import load


def receipt(path):
    raw = path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def run():
    primary,stage = load('primary'),load('union')
    hist = load('conditional')['hist']
    assert primary['null_sha256']==u32digest(nulls())
    assert primary['raw_with_offsets']==1176*2*3*2*2*3*16
    assert len(OFF)==16 and sum(hist)==N and hist[4]>0
    assert len(load('audit')['duplicate_targets'])==46
    assert load('deal')['S']==S
    assert load('origins')['groups'][0][:3]==['lumikki',[0,1,3,4],[0x7486f6ac,0x5bfc21b9]]
    assert both(0x7486f6ac)==(0x7486f6ac,0xacf68674)
    assert len(load('tables')['plants'])==120
    assert len(load('plants')['examples'])==192
    assert len(load('retry')['plants'])==60
    assert len(load('imports')['plants'])==14
    assert load('expanded')['plants']==360
    assert not stage['includes_S']
    assert all(not load(name)['hits'] for name in stage['stages'])
    assert stage['stages']['retry']['count']==stage['bytes']//4
    controls = load('control_paths')['rows']
    assert sorted(idx for row in controls for idx in row[1])==stage['final_null_indices']
    assert sum(bool(row[2]) for row in controls)==stage['stages']['retry']['cumulative_overlap']
    assert len(load('witness'))==10
    assert [r['possible'] for r in load('held')['layers']]==[2,0]
    assert len(load('collision')['profiles'])==60
    assert sum(r['weighted_fraction']>.01 for r in load('conditional')['profiles'])==54
    assert len(load('retry')['per_setup'])==60
    counts=[r['preimage_count'] for r in load('retry')['per_setup']]
    assert sum(counts)==100 and counts.count(0)==56
    narrow,wide=load('rounding'),load('intervals')
    assert narrow['status']==wide['status']=='complete'
    for k in ['one','two']:
        for row in narrow[k]:
            other=next(t for t in wide[k] if t['end']==row['end'] and t['bins']==row['bins'])
            assert set(row['allow_held'])<=set(other['possible'])
    assert not any(t['allow_held'] for t in narrow['two'])
    assert sum(bool(t['possible']) for t in wide['two'])==16
    starts={S*pow(A,-d,P)%P for t in wide['one'] for d in t['possible']}
    assert len({t['end']*pow(A,-d,P)%P for t in wide['two']
                if t['end'] in starts for d in t['possible']})==216
    assert load('equal_width')['status'] in ('complete','UNKNOWN')
    # Hash only the requested field projection, never the source registry file.
    projection = json.dumps(list(read_pairs()),ensure_ascii=True,separators=(',',':')).encode()
    inputs = ['data/derived/messages.json','data/derived/trigrams.csv',
              'results/tier1_lore_prefix_cuts_20261015/MANIFEST.json',
              'results/work/W671/provenance.json','scripts/work/W671/provenance.py','scripts/work/W671/rounding.py',
              'scripts/tier1_game_seeded_keyword_autokey.py','scripts/tier1_hash_dictionary.py',
              'scripts/noita_native_rng.py','scripts/tier1_game_seeded_xgak.py',
              'scripts/tier1_sorted_seeded_deck.py','scripts/tier1_lore_prefix_cuts.py']
    bulk = []
    for summary in [stage,load('forward')]:
        info = receipt(Path(summary['path']))
        assert all(summary[k]==v for k,v in info.items())
        bulk.append(info)
    root = Path('scripts/work/W681')
    scripts = [receipt(p) for p in sorted(root.iterdir()) if p.suffix in ('.py','.cpp','.sh')]
    save('manifest.json',dict(regenerate='bash scripts/work/W681/replay.sh',
        python=sys.version,platform=platform.machine(),numpy=np.__version__,
        unicode=unicodedata.unidata_version,compiler='Apple clang++ 21.0.0, -O3 -std=c++17',
        input_projection='compact ASCII JSON list of [word,seed_spelling] in source order',
        input_projection_sha256=hashlib.sha256(projection).hexdigest(),
        inputs=[receipt(Path(p)) for p in inputs],scripts=scripts,bulk=bulk))
    files = list(OUT.iterdir())
    sizes = [f.stat().st_size for f in files]
    assert all(f.suffix=='.json' for f in files) and max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(files),'result files, total',sum(sizes),'largest',max(sizes))


if __name__ == '__main__':
    run()
