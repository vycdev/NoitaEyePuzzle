"""Reconcile compact records, check cutoff direction, and independently tally all calls."""
import hashlib
import json
import math
from decimal import Decimal as D, getcontext
from pathlib import Path
import random
import struct

G = Path('generated/work_W490')
R = Path('results/work/W490')


def read(name):
    return json.loads((R/(name+'.json')).read_text())


def digest(path):
    raw = path.read_bytes()
    return [len(raw),hashlib.sha256(raw).hexdigest()]


def check_tails(m,receipt):
    # Recompute binomial CDF via adjacent ratios with 50 significant digits.
    q = 1-(D(31)/32)**(D(1)/m)
    k = receipt['limit']['k']
    mass = (1-q)**200000
    tail = D(1)
    for i in range(k):
        previous = tail
        tail -= mass
        mass *= (200000-i)*q/((i+1)*(1-q))
    assert tail<=D(1)/480<previous
    assert abs(float(tail)-receipt['limit']['tail'])<1e-10
    return str(tail)


def random_order(*parts):
    return random.Random(':'.join(map(str,('W490','dependence')+parts)))


def risks(cell,manifest):
    # Use the permuted slot labels directly, never invert the stored arrays.
    path = G/(cell+'_eval.bin')
    fmt = struct.Struct('=101d101B')
    result = read(cell+'_risk')
    print(cell,'law: individual%, null/1024, correct, wrong, regrouped%, adjusted p')
    records = fmt.iter_unpack(path.read_bytes())
    for law in ('Pool','Branch','Rune'):
        targets = result[law]
        counts = {k:[0]*5 for k in targets}
        for i in range(1024):
            record = next(records)
            order = list(range(101))
            random_order(cell,law,'eval',i,'perm').shuffle(order)
            priority = list(range(101))
            random_order(cell,law,i,'ties').shuffle(priority)
            decoys = [v for j,v in enumerate(record[:101]) if order[j]!=100]
            mixed = sorted((record[j],priority[slot],slot,record[101+j])
                           for j,slot in enumerate(order) if slot)
            peak,_,slot,tag = mixed[-1]
            for key,entry in targets.items():
                c = entry['threshold']
                line = counts[key]
                line[0] += sum(x>c for x in decoys)
                line[1] += int(max(decoys)>c)
                line[2] += int(peak>c and slot==100)
                line[3] += int(peak>c and slot!=100)
                line[4] += int(peak>c and tag==record[101+order.index(100)])
        for k in ('original','single','independent','matched'):
            v = targets[k]
            assert counts[k]==[round(v['individual']*102400),v['calls'],v['mixedCorrect'],
                               v['mixedWrong'],v['matches']]
            print(law,k,round(v['individual']*100,4),*counts[k][1:],
                  round(v['regroup']['exact']*100,2),v.get('bonferroni',''))
    assert next(records,None) is None
    for stage in ('cal','eval'):
        p = G/(cell+'_'+stage+'.bin')
        assert digest(p)==read(cell+'_'+stage)['pin']
        manifest[p.name] = digest(p)


def main():
    getcontext().prec = 50
    manifest = {}
    for f,expected in [('blind.jsonl',read('seal')),('table.json',read('freeze')['table'])]:
        assert digest(G/f)==expected
        manifest[f] = expected
    for key in ('design','judge'):
        assert digest(Path(__file__).with_name(key+'.py'))==read('freeze')[key]
    primary,menus = read('primary'),read('menus')
    tails = read('tails')
    errors = {}
    for cell in ('EN2','EN3','FI2','FI3'):
        p = G/(cell+'.bin')
        assert digest(p)==read(cell)['pin']
        manifest[p.name] = digest(p)
        for m in (10,100,1000):
            row = tails[cell][str(m)]
            errors[m] = check_tails(m,row)
            if m==1000:
                continue
            passed = hit = calls = winners = 0
            floor = read('freeze')[cell[:2]]['floor']
            for menu in menus[cell]:
                s = menu['slot']
                d = menu['negative'][:m]
                passed += sum(x>floor for x in d)
                calls += max(d)>floor
                hit += menu['plant']>floor
                d[s] = menu['plant']
                assert d.count(max(d))==1
                winners += d[s]==max(d) and d[s]>floor
            metrics = primary[cell]['metrics']
            assert math.isclose(metrics[str(m)+'_single'][0],passed/(32*m))
            assert metrics[str(m)+'_null'][0]==calls/32
            assert metrics[str(m)+'_correct'][0]==winners/32
            assert metrics['passP'][0]==hit/32
            print(cell,m,passed,calls,hit,winners)
        risks(cell,manifest)
    for law in ('Pool','Rune'):
        path = G/(law+'.jsonl')
        assert digest(path)==read(law+'_seal')
        manifest[path.name] = digest(path)
        v = read(law+'_verify')
        assert v['maxError']<.02
        assert v['lookup']['calls']==v['rank']['calls']>=v['budget']['calls']
        assert v['rank']['correct']>=v['budget']['correct']
    assert sorted(manifest)==sorted(p.name for p in G.iterdir() if p.name!='.gitignore')
    (R/'audit.json').write_text(json.dumps(dict(bulk=manifest,upper_tail=errors),
                                              sort_keys=True)+'\n')


if __name__=='__main__':
    main()
