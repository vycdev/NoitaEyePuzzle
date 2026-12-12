"""Fast read-only cross-check after all W552 runs. Run from repository root."""
import hashlib
import json
import math
from decimal import Decimal as D, localcontext
from pathlib import Path

OUT = Path('results/work/W552')
SCRIPTS = Path('scripts/work/W552')
FILES = ('primary naming capacity capacity_replay short short_replay waste waste_replay '
         'rare pooled neutral dual dual_check partitions partitions_check convolution '
         'joint promotion literal paired paired_replay boundary').split()


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def target(rec,lang):
    model = json.loads(Path(f'results/work/W534/composite-{lang}-model.json').read_text(),parse_float=D)
    with localcontext() as ctx:
        ctx.prec = 48
        mean = [sum(D(x)/n for x,n in zip(row,model['lengths']))/9 for row in zip(*rec['rows'])]
        obs = rec[lang]['eye']
        gs = []
        for name in model['arms']:
            m = model[lang][name]
            diff = [u-v for u,v in zip(mean,m['mu'])]
            q = sum(diff[i]*v*diff[j] for i,row in enumerate(m['precision']) for j,v in enumerate(row))
            assert abs(float(q)-obs['Q'][name])<1e-9
            gs.append(-(q+m['logdet'])/2)
            cell = rec['cells'][lang+'-'+name]
            assert cell['Q']['bounds'][-1]<q and cell['Q']['ge']==0
            assert cell['accepted']==1024 and cell['attempts']<=10000
            assert cell['calls']>=800 if name=='scaled' else cell['calls']<=55
            assert cell['S']['bounds'][0]>obs['S'] and cell['S']['ge']==1024
        s = gs[0]-max(gs[1:])
        assert s<model[lang]['cut'] and abs(float(s)-obs['S'])<1e-9


def main():
    for path in SCRIPTS.glob('*.py'):
        compile(path.read_text(),str(path),'exec')
    sizes = [(OUT/(stem+'.json')).stat().st_size for stem in FILES]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    rec = read('primary')
    for key,v in rec['inputs'].items():
        assert hashlib.sha256(Path(key).read_bytes()).hexdigest()==v
    assert not rec['signal'] and set(rec['q_holm'].values())=={8/1025}
    assert set(rec['s_holm'].values())=={1}
    rare = read('rare')['E']
    assert [r['distinct'] for r in rare]==list(map(sum,rec['rows']))
    assert sum(r['distinct'] for r in rare)==558 and max(r['min_letters'] for r in rare)==29
    assert max(read('pooled')['matched'])==27
    assert max(r['distinct'][-1] for r in rec['cells'].values())==417
    for lang in ('EN','FI'):
        target(rec,lang)
        cap = read('capacity')[lang]
        assert len(cap)==50 and max(max(r['maxima'][:2]) for r in cap)<56
        assert sum(r['windows'] for r in cap)==read('capacity_replay')[lang][0]
        rows = read('short')[lang]
        assert len(rows)==50 and rows==read('short_replay')[lang]
        for j,r in enumerate(rows):
            waste = read('waste')[lang][j]
            audit = read('waste_replay')[lang][j]
            assert r['survivors']==waste['raw']==audit.get('cases',0)
            assert waste['open']==audit.get('uncertified',0)==0
            assert waste['queries']==audit.get('queries',0)
        pair = read('paired')[lang]
        other = read('paired_replay')[lang]
        assert all(pair[k]==other[k] for k in ('cross','sha256'))
        a,b = pair['cross']
        assert sum(a+b)==4096
        n = a[1]+b[0]
        # Independent cumulative binomial check using the complementary middle.
        mid = sum(math.comb(n,i) for i in range(min(a[1],b[0])+1,max(a[1],b[0])))
        assert ((1<<n)-mid)/(1<<n)==pair['tail']
        for arm in ('scaled','packet','matched','apportioned'):
            key = lang+'-'+arm
            joint = read('joint')[key]
            assert joint['accepted']==1024 and joint['attempts']<=10000
            assert joint['calls'][-1]<=joint['calls'][-2]<=joint['calls'][-3]<=min(joint['calls'][:2])
            literal = read('literal')[key]
            assert literal['attempts']-literal['coverage_rejections']-literal['fork_rejections']==1024
    for name in ('dual','partitions'):
        assert read(name+'_check')['minimum']==26
        r = read('convolution')[name]
        assert r['required']<=r['restricted']<=r['unrestricted']
    assert read('boundary')['distinct'][3]==61
    assert min(read('neutral')['adjusted'].values())>.05
    assert read('promotion')['EN']['cases']==read('promotion')['FI']['cases']==256
    print('PASS',len(FILES),'JSON receipts, total',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    main()
