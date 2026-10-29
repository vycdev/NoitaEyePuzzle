import json
from fractions import Fraction
from pathlib import Path
p=Path(__file__).resolve().parent;rows=[json.loads(x) for x in (p/'generated/main_v2_scores.jsonl').open()];z=json.loads((p/'RESULT_V2.json').read_text());out={};discrepancies=[]
for arm,part in [('TB3','tb3'),('T0','t0')]:
 for lang in ['pooled','en','fi']:
  xs=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang)];key=arm+'_'+lang;out[key]={}
  for field,ref,fkey in [('b','110.9041095890411','b_fraction'),('flatness','155.4469328140214','flat_fraction')]:
   exact=sorted(Fraction(*r[fkey]) for r in xs);rf=Fraction(ref);v=z[part][lang]['scalars'][field];lo=(len(xs)+39)//40;hi=(39*len(xs)+39)//40
   le=sum(x<=rf for x in exact);ge=sum(x>=rf for x in exact);inside=exact[lo-1]<=rf<=exact[hi-1];assert inside==v['contains'] and abs(float(exact[lo-1])-v['interval'][0])<1e-9 and abs(float(exact[hi-1])-v['interval'][1])<1e-9
   out[key][field]=dict(exact_endpoints=[str(exact[lo-1]),str(exact[hi-1])],exact_le=le,exact_ge=ge,frozen_float_le=v['le'],frozen_float_ge=v['ge'],contains=inside)
   if (le,ge)!=(v['le'],v['ge']):discrepancies.append(dict(cohort=key,field=field,exact_le=le,exact_ge=ge,frozen_float_le=v['le'],frozen_float_ge=v['ge']))
assert len(discrepancies)==4 and all(x['cohort'].startswith('T0_') for x in discrepancies)
(p/'EXACT_COHORT_AUDIT_V2.json').write_text(json.dumps({'status':'DISCREPANCY','comparison':'exact rational packet values and literal published decimals','impact':'T0 b and flatness inclusive side counts differ in pooled and Finnish tables; endpoints and containment agree. Frozen outputs remain unchanged. TB3 side counts, all endpoints and decisions agree.','discrepancies':discrepancies,'cohorts':out},indent=2)+'\n')
