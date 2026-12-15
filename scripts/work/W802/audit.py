"""Cross-check compact receipts and recalculate the decisions from integer counts."""
import hashlib
from fractions import Fraction
from itertools import product
from verify import c,records,obj
from phase import best,PER,DELAY


def scope(part,n,delay=False):
    for j,(count,s,ss,_,top,hit) in enumerate(part['stats']):
        assert count==((65536+(j>=4)) if delay else n)
        assert s*s<=ss*count and ss<=top*s and top<=part['den'][j%2]
        assert bool(hit)==(top*50>=part['den'][j%2])
    return best(part)


def main():
    report = {}
    primary = obj('eyes')
    score = max(Fraction(*v) for v in primary['cells'])
    assert score==Fraction(656,50918) and primary['draws']==1999
    assert primary['hit']==0 and min(primary[a]['ge'] for a in 'HS')>19
    assert sum(int(x['hit']) for x in records('batch'))==0
    pw = records('power')
    vis = records('visibility')
    genuine = records('genuine')
    groups = {}
    for lang,act,arm in product(('EN','FI'),('50','100'),'TU'):
        def select(rows):
            return [x for x in rows if (x['lang'],x['act'],x['arm'])==(lang,act,arm)]
        cases = select(pw)
        hits = sum(int(x['hit']) for x in cases)
        assert len(cases)==200 and (hits>=160 if arm=='T' else hits<=4)
        xs = select(vis)
        early = [x for x in xs if int(x['start'])<48]
        poss = sum(int(x['n']) for x in early)
        assert poss==sum(int(x['n1' if int(x['cell'])%2==0 else 'n3']) for x in cases)
        correct = sum(int(x['exact']) for x in early)
        row, = select(genuine)
        assert int(row['equal'])==sum(int(x['given_num']) for x in cases)
        assert all(int(x['clean'])+int(x['returned'])==int(x['exact'])<=int(x['n']) for x in xs)
        groups[lang+act+arm] = dict(hits=hits,correct=correct/poss,
            precision=int(row['genuine'])/int(row['equal']),recall=int(row['genuine'])/int(row['possible']),
            by_window=[int(x['exact'])/int(x['n']) for x in xs])
    report['calibration']=groups
    cond = records('conditional')
    assert len(set((x['cell'],x['lang'],x['act'],x['version']) for x in cond))==len(cond)==96
    assert all((Fraction(x['min'])>score)==(int(x['le_eye'])==0) for x in cond)
    report['conditional'] = dict(minimum=float(min(Fraction(x['min']) for x in cond)),
        own=sum(int(x['reject_own']) for x in cond),worst_eye=max(int(x['le_eye']) for x in cond),
        min_batch=min(int(x['reject_batch']) for x in cond))
    assert report['conditional']['own']<=.02*99*96 and report['conditional']['worst_eye']<=9
    delay = obj('delay_eyes')['eyes']
    v = scope(delay['real'],DELAY,True)
    assert v==Fraction(821,50918)
    for d in [delay]+list(obj('delay_batch').values()):
        ref = best(d['real'])
        for arm in 'HS':
            n = d['null'][arm]
            assert n['ge']==sum(Fraction(a,b)>=ref for a,b,_ in n['draws'])
            assert len(n['draws'])==199 or (n['ge']==2 and d is not delay)
    assert all(max(d['null'][a]['ge'] for a in 'HS')>=2 for d in obj('delay_batch').values())
    assert max(map(best,obj('price')['controls'].values()))<Fraction(1,50)
    assert max(best(d['real']) for d in obj('delay_batch').values())<Fraction(1,50)
    effect = obj('effect')
    assert len(effect)==8
    for key,res in effect.items():
        assert sum(res['settings'])==len(res['scores'])==999
        assert min(Fraction(a,b) for a,b in res['scores'])>=Fraction(1,50)>v
    orbit = obj('orbit')
    end = 0
    peak = Fraction(0)
    hits = 0
    for part in orbit['parts']:
        assert part['start']==end
        end+=part['n']
        peak=max(peak,scope(part,part['n']))
        hits+=sum(r[5] for r in part['stats'])
    assert end==orbit['covered']<=PER and peak>=v
    report['orbit'] = dict(covered=end,rest=PER-end,cells=8*end,peak=str(peak),hits=hits,
        physical=sum(part['physical'] for part in orbit['parts']),
        maxima=[max(part['stats'][i][4] for part in orbit['parts']) for i in range(8)])
    print(report)
    names = ('checks.json power.tsv batch.tsv eyes.json forks.tsv conditional.tsv visibility.tsv genuine.tsv '
             'effect.json delay_batch.json delay_eyes.json aliases.json price.json replay_price.json orbit.json').split()
    report['sha256'] = {s:hashlib.sha256((c.OUT/s).read_bytes()).hexdigest() for s in names}
    c.m.dump('audit.json',report)
    sizes = [(c.OUT/s).stat().st_size for s in names+['audit.json']]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),'receipts, bytes',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    main()
