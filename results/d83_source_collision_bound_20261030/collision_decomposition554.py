"""Post-main sharpening of a valid bound; frozen predictor/selection unchanged."""
from common554 import *
from fractions import Fraction
import collections,itertools
def rat(n,d):
    f=Fraction(n,d);return dict(numerator=f.numerator,denominator=f.denominator,value=float(f))
def run():
    clock('stage5_collision_decomposition_before')
    cells=json.loads((D/'CELLS.json').read_text());rank=json.loads((D/'RANKING.json').read_text());cal=[json.loads(s) for s in (G/'calibration.jsonl').read_text().splitlines()];rr=json.loads((G/'ranking_rows.json').read_text());out=[]
    for arm in rank['selected']+['D83_majority']:
        total=collections.Counter();bybook=[]
        for q in cal:
            k=next(k for k in cells if k['id']==arm and k['A']==(27 if q['book']<3 else 30));z=collections.Counter()
            for x,y in itertools.combinations(q['pt'],2):
                f=next(i for i,(a,b) in enumerate(zip(x,y)) if a!=b);s,t=1,0;same_updates=True
                for lag in range(33):
                    a,b=x[f+lag],y[f+lag]
                    if lag and k['read'][a]==(s*k['read'][b]+t)%83:
                        if a!=b:z['unequal_reader']+=1
                        elif (s,t)==(1,0):z['collision_prefix_common' if same_updates else 'rejoined_identity_common']+=1
                        else:
                            assert s==-1;z['reflection_common']+=1
                    same_updates &= (k['alpha'][a],k['beta'][a])==(k['alpha'][b],k['beta'][b])
                    t=k['alpha'][a]*(t-k['beta'][a]+s*k['beta'][b])%83;s=k['alpha'][a]*s*k['alpha'][b]
            want=next(r['S2'] for r in next(r['rows'] for r in rr if r['id']==arm) if r['rep']==q['rep'] and r['book']==q['book'])
            assert sum(z.values())==want
            total.update(z);bybook.append(dict(book=q['book'],rep=q['rep'],counts=dict(z)))
        out.append(dict(id=arm,exact_expected_S2=rat(sum(total.values()),144),sharpened_collision_lower_bound=rat(total['collision_prefix_common'],144),contributions={name:rat(total[name],144) for name in ('collision_prefix_common','rejoined_identity_common','reflection_common','unequal_reader')}))
    save('COLLISION_DECOMPOSITION.json',dict(status='PASS',timing='post-main explanatory sharpening, within original Stage1 75-minute time allowance; not used for selection, frozen prediction, pilot gate or verdict',source_groups=144,canonical_integer_sum_comparisons=576,arms=out))
    clock('stage5_collision_decomposition_checkpoint')
if __name__=='__main__':run()
