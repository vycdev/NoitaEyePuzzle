"""Post-seal independent closed-row aggregation; no packet generation or model tuning."""
import json,collections
from pathlib import Path
from scipy.stats import beta
P=Path(__file__).resolve().parent
rows=[json.loads(s) for s in (P/'generated/main285_pairs.jsonl').read_text().splitlines()]
reported=json.loads((P/'MAIN_AGGREGATE.json').read_text());out={}
for arm in ('TB3','RP16','FA16','SR12'):
 out[arm]={}
 for lang in ('all','en','fi'):
  selected=[r for r in rows if r['arm']==arm and (lang=='all' or r['language']==lang)]; groups=collections.defaultdict(list)
  for r in selected:groups[r['trial']].append(r)
  hist=collections.Counter(); group_lmax=collections.Counter();group_n4=collections.Counter();group_n8=collections.Counter();group_rf=[]; run=mask=strict=extended=exact13=longer=0
  for rs in groups.values():
   lengths=[length for r in rs for _,length in r.get('runs',[])];hist.update(lengths)
   mx=max(lengths,default=0);group_lmax[mx]+=1;group_n4[sum(x>=4 for x in lengths)]+=1;group_n8[sum(x>=8 for x in lengths)]+=1
   total=sum(lengths);group_rf.append(sum(x for x in lengths if x>=2)/total if total else None)
   run+=mx>=13;exact13+=mx==13;longer+=mx>13;mask+=any(r.get('mask',False) for r in rs);strict+=any(r.get('strict24',False) for r in rs);extended+=any(r.get('extended',False) for r in rs)
  old=reported[arm][lang];n=len(groups)
  assert old['groups']==n and old['run_groups']==run and old['mask_groups']==mask and old['hist']=={str(k):v for k,v in sorted(hist.items())}
  assert old['eligible_pairs']==sum(r['eligible'] for r in selected) and old['mask_eligible_pairs']==sum(r.get('mask_eligible',False) for r in selected)
  assert old['mask_pairs']==sum(r.get('mask',False) for r in selected) and old['N4']==sum(k*v for k,v in group_n4.items()) and old['N8']==sum(k*v for k,v in group_n8.items())
  expected=lambda k:[0 if not k else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
  assert old['run_ci']==expected(run) and old['mask_ci']==expected(mask)
  assert old['max']==max(group_lmax,default=0)
  assert old['strict24_pairs']==sum(r.get('strict24',False) for r in selected) and old['extended_pairs']==sum(r.get('extended',False) for r in selected)
  assert old['returns']==sum(k*v for k,v in hist.items()) and old['RF_numerator']==sum(k*v for k,v in hist.items() if k>=2)
  assert old['RF']==(old['RF_numerator']/old['returns'] if old['returns'] else None)
  out[arm][lang]={'exact13_groups':exact13,'longer_groups':longer,'strict24_groups':strict,'extended_groups':extended,'Lmax_hist':dict(sorted(group_lmax.items())),'N4_hist':dict(sorted(group_n4.items())),'N8_hist':dict(sorted(group_n8.items())),'group_RF':group_rf}
(P/'MAIN_INDEPENDENT_AGGREGATE.json').write_text(json.dumps({'status':'PASS','summary':out},indent=2)+'\n')
