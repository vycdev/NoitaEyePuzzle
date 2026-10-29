#!/usr/bin/env python3
"""Additional post-seal audit, not part of frozen comparator."""
import pathlib,json,collections,hashlib,statistics
from scipy.stats import beta
R=pathlib.Path(__file__).resolve().parent;G=R/'generated';P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/structure_floor_corruption_sensitivity_20261029/generated')
def read(p):return [json.loads(x) for x in p.read_text().splitlines()]
design=json.loads((G/'design.json').read_text());baselines={p['trial']:p for p in read(G/'baseline.jsonl')}
def lcp(a,b):
 for n,(x,y) in enumerate(zip(a,b)):
  if x!=y:return n
 return min(len(a),len(b))
rows=read(G/'main_closed.jsonl'); old=read(P/'main_observations.jsonl'); meas=read(G/'main_measure.jsonl');certificates=read(P/'main_certificates.jsonl'); tables=json.loads((G/'main_tables.json').read_text());errors=[];cert=0
hist={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def historical(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in hist
for o,r,m,c in zip(old,rows,meas,certificates):
 if c['closure_count']!=o['score']['closures'] or c['closure_status']!=o['score']['closure_status'] or c['noncommuting_count']!=o['score']['noncommuting'] or c['triangle_conflicts']!=o['score']['triangle_failures']:errors.append([r['trial'],r['quota'],'certificate metadata'])
 ac=r['accounting'];counts=collections.Counter('already_broken' if a['was_already_broken'] else 'broken' if a['action_broken'] else 'unbreakable' for a in ac['actions'])
 for i,(a,b) in enumerate(zip(o['log'],ac['actions'])):
  status='already_broken' if b['was_already_broken'] else 'broken' if b['action_broken'] else 'unbreakable'
  if (a['id'],a['status'],a['final_broken'])!=(b['id'],status,b['final_broken']):errors.append([r['trial'],r['quota'],'action',i])
 if len(o['log'])!=len(ac['actions']):errors.append([r['trial'],r['quota'],'action length'])
 for key in ('already_broken','broken','unbreakable'):
  if o['counts'].get(key,0)!=counts[key]:errors.append([r['trial'],r['quota'],'count',key])
 source=baselines[r['trial']]['S'];cuts=[max(lcp(source[i],source[j]) for j in range(len(source)) if j!=i) for i in range(len(source))];original=design['original'][str(r['trial'])];clipped=sum(max(0,min(original[a['id']]['other_end'],cuts[original[a['id']]['j']])-original[a['id']]['other_start']) for a in ac['actions'] if not a['was_already_broken']);
 if o['counts'].get('protected_conflicts',0)!=clipped:errors.append([r['trial'],r['quota'],'protected conflicts',o['counts'].get('protected_conflicts',0),clipped])
 for a,b,x in m['cert']['noncommuting']:
  if historical(m['H'][a]) and historical(m['H'][b]):errors.append([r['trial'],r['quota'],'historical pair'])
  cert+=1
original_tables=json.loads((P/'main_tables.json').read_text())
for group in ('pooled','en','fi'):
 for quota in ([0,1],[1,10],[1,4],[1,2],[3,4]):
  z=[r for r in rows if r['quota']==quota and (group=='pooled' or r['language']==group)];tab=tables[group][str(quota)]
  before=original_tables[group][f'{quota[0]}/{quota[1]}'];fractions=[x['accounting']['broken_original']/x['accounting']['original_count'] if x['accounting']['original_count'] else 0 for x in z];selected=[x['accounting']['broken_selected']/x['accounting']['selected'] for x in z if x['accounting']['selected']];edits=[x['accounting']['edit_count'] for x in z]
  for field,vals in [('original_fraction_broken',fractions),('selected_fraction_broken',selected),('edits',edits)]:
   expected={'min':min(vals),'max':max(vals),'median':statistics.median(vals)} if vals else None
   if before[field]!=expected:errors.append([group,quota,field,before[field],expected])
  if before['n']!=len(z) or before['doubles']!=sum(x['accounting']['doubles'] for x in z):errors.append([group,quota,'n/doubles'])
  for item in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint'):
   k=sum(x['score']['joint'] if item=='joint' else x['score']['hits'][item] for x in z)
   if k!=tab['items'][item]['hits']:errors.append([group,quota,item,'aggregate'])
   baseline={x['trial']:x for x in rows if x['quota']==[0,1] and (group=='pooled' or x['language']==group)}
   def hit(x):return x['score']['joint'] if item=='joint' else x['score']['hits'][item]
   gains=sum(bool(hit(x)) and not hit(baseline[x['trial']]) for x in z);losses=sum(not hit(x) and bool(hit(baseline[x['trial']])) for x in z);n=len(z);ci=[0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)];entry=tab['items'][item]
   if gains!=entry['paired_gains'] or losses!=entry['paired_losses'] or n!=entry['n'] or entry['unknown']!=0 or any(abs(a-b)>1e-12 for a,b in zip(ci,entry['reference_ci95'])):errors.append([group,quota,item,'paired or interval'])
output={'classification':'posthoc additional audit, not part of pre-pilot frozen comparator','rows':len(rows),'additional_action_fields':True,'certificate_historical_exclusion_checks':cert,'independent_aggregate_counts_checked':105,'errors':errors}
(R/'POSTHOC_AUDIT.json').write_text(json.dumps(output,indent=2)+'\n');print('posthoc errors',len(errors),'noncommuting certificate exclusions',cert)
