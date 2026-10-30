"""Post-census point comparison against the exposed step-655 paired tables."""
import json,pathlib,collections,time,datetime
from fractions import Fraction as F
P=pathlib.Path(__file__).resolve().parent;rows=json.loads((P/'generated/rows.json').read_text()); old=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/SUMMARY.json').read_text());t0=time.monotonic();out={}
for key,target in old['paired'].items():
 scope,pair=key.rsplit('/',1);a,b=pair.split('-');selected=[r for r in rows if scope=='all' or scope==r['language'] or scope=='book/'+r['language']+'/'+str(r['book'])];by={(r['trial'],r['arm']):r for r in selected};ts=sorted(t for t,arm in by if arm==a and (t,b) in by);cross=collections.Counter(by[t,a]['H']['status']+' / '+by[t,b]['H']['status'] for t in ts);finite=[t for t in ts if by[t,a]['H']['status']==by[t,b]['H']['status']=='FINITE'];c=[[sum(by[t,arm]['counts'][i] for t in ts) for i in range(4)] for arm in (a,b)];diff=[F(c[0][i],c[0][i+1])-F(c[1][i],c[1][i+1]) for i in (0,2)];mean=sum((F(*by[t,a]['H']['value'])-F(*by[t,b]['H']['value']) for t in finite),F())/len(finite) if finite else None
 assert dict(cross)==target['status_pairs'] and len(finite)==target['point']['finite_complete'],key
 for v,k in zip(diff,('early','late')):assert abs(float(v)-target['point'][k])<1e-14,(key,k)
 assert (mean is None and target['point']['finite_H'] is None) or abs(float(mean)-target['point']['finite_H'])<1e-12,key
 out[key]={'n':len(ts),'status_pairs':dict(sorted(cross.items())),'complete_finite':len(finite),'early_difference':[diff[0].numerator,diff[0].denominator],'late_difference':[diff[1].numerator,diff[1].denominator],'mean_finite_H_difference':[mean.numerator,mean.denominator] if mean is not None else None}
(P/'PAIRED_COMPARISON.json').write_text(json.dumps({'tables':out,'all_655_points_agree':True,'seconds':time.monotonic()-t0,'bootstrap_note':'Independent seed/order; Monte Carlo intervals need not coincide.'},indent=2,sort_keys=True)+'\n')
with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'paired_compare_done','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':time.time()-1793356893})+'\n')
