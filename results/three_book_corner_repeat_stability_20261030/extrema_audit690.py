import json
from fractions import Fraction
import measure690 as m,pilot690 as p
for study in ('644','661'):
 p.clock('extrema_audit_'+study+'_before');d=json.loads((m.G/('tables_'+study)/'TABLES.json').read_text());checks=0
 for key,item in d['extrema'].items():
  scope,pair,event,weight=key.split(' / ');full=d['masks']['reference'][scope]['contrasts'][pair][event][weight];assert item['reference']==full
  vals={k:Fraction(v[scope]['contrasts'][pair][event][weight]) for k,v in d['masks'].items() if k!='reference' and v[scope]['contrasts'][pair][event][weight] is not None};undefined=[k for k,v in d['masks'].items() if k!='reference' and v[scope]['contrasts'][pair][event][weight] is None];assert sorted(item['undefined_masks'])==sorted(undefined)
  if vals:
   lo,hi=min(vals.values()),max(vals.values());assert item['minimum']==str(lo) and item['maximum']==str(hi);assert sorted(item['minimum_masks'])==sorted(k for k,v in vals.items() if v==lo);assert sorted(item['maximum_masks'])==sorted(k for k,v in vals.items() if v==hi)
   if full is not None:
    f=Fraction(full);assert sorted(item['sign_reversals'])==sorted(k for k,v in vals.items() if f*v<0);assert sorted(item['ties'])==sorted(k for k,v in vals.items() if v==0);assert item['changes']=={k:str(v-f) for k,v in vals.items()}
  checks+=1
 # Independently parse every Markdown row against the serialized extrema.
 lines=(m.G/('tables_'+study)/'TABLES.md').read_text().splitlines(); actual=[line for line in lines if line.startswith('| ')][1:];assert len(actual)==len(d['extrema'])
 for line in actual:
  v=[x.strip() for x in line.strip('|').split('|')];key=' / '.join(v[:4]);x=d['extrema'][key];assert v[4:]==[str(x.get('reference')),str(x.get('minimum')),str(x.get('maximum')),str(len(x.get('sign_reversals',[]))),str(len(x.get('ties',[]))),str(len(x['undefined_masks']))]
 (m.D/('EXTREMA_VALIDATION_'+study+'.json')).write_text(json.dumps({'status':'PASS','extrema_records':checks,'independent_ties_changes_undefined_and_markdown':True},indent=2)+'\n');p.clock('extrema_audit_'+study+'_checkpoint')
