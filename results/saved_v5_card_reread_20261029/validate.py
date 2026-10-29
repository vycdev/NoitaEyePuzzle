import json,math,pathlib,hashlib,collections,sys
P=pathlib.Path(__file__).resolve().parent
rows=json.loads((P/'generated/rows.json').read_text()); cs=json.loads((P/'COHORTS.json').read_text()); membership=json.loads((P/'MEMBERSHIP.json').read_text()); counts=collections.Counter((x['cohort'],x['pattern'],x['corner'],x['onset']) for x in membership for _ in range(x['count']))
assert sum(counts.values())==sum(len(v) for v in rows.values())
def number(x):return math.inf if x=='+inf' else x
for key,rs in rows.items():
 c=cs[key];patterns=collections.Counter();on=[];sensitive=[];v4=[];box=[]
 for r in rs:
  corner=r['b']>=110.904 and r['S2']<=66;onset=corner and r['E8'] is not None and r['E8']<=.227
  bits=''.join('1' if r['marginal'][i] is not None and number(c['marginals'][i]['lo'])<=number(r['marginal'][i])<=number(c['marginals'][i]['hi']) else '0' for i in range(4))
  patterns[(key,bits,int(corner),int(onset))]+=1
  if onset:on.append(r['trial'])
  if corner and r['E8'] is not None and r['E8']<=15/66:sensitive.append(r['trial'])
  if onset and number(r['D66'])<=7.814727903251179:v4.append(r['trial'])
  if onset and bits=='1111':box.append(r['trial'])
  assert sum(r['bins'])==sum(r['lag_counts']) and sum(r['bin_opportunities'])==sum(r['lag_opportunities'])
 assert all(counts[k]==v for k,v in patterns.items()) and sum(patterns.values())==len(rs)
 assert sorted(on)==sorted(c['onset_ids']) and sorted(sensitive)==sorted(c['sensitivity_15_66_ids']) and sorted(v4)==sorted(c['v4_ids']) and sorted(box)==sorted(c['empirical_box_onset_ids'])
 accepted=on if c['v5_cohort'] else []
 assert sorted(set(accepted)-set(v4))==c['gained_vs_v4'] and sorted(set(v4)-set(accepted))==c['lost_vs_v4']
 for i,it in enumerate(c['marginals']):
  v=sorted(number(r['marginal'][i]) for r in rs if r['marginal'][i] is not None);assert len(v)==it['n'] and len(rs)-len(v)==it['undefined']
  assert v[math.ceil(.025*len(v))-1]==number(it['lo']) and v[math.ceil(.975*len(v))-1]==number(it['hi'])
# canonical compact tables reproduce byte for byte from parsed data
for filename in ['COHORTS.json','MEMBERSHIP.json']:
 p=P/filename; raw=p.read_bytes(); assert (json.dumps(json.loads(raw),indent=2,sort_keys=True,allow_nan=False)+'\n').encode()==raw
out={'status':'PASS','separate_aggregation':'all patterns and counts','conservation':'all rows','byte_reproduction':['COHORTS.json','MEMBERSHIP.json'],'cohorts':len(rows),'rows':sum(map(len,rows.values()))}
(P/'AGGREGATION_VALIDATION.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
