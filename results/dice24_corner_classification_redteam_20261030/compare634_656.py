#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json
import rebuild656 as m
m.clock('continuation_before_634_comparison')
rows=json.loads((m.G/'continuation_rows.json').read_text());new=json.loads((m.P/'CONTINUATION_TABLES.json').read_text());old=json.loads((m.ROOT/'results/dice24_gate_anatomy_census_20261030/TABLES.json').read_text());d={(r['trial'],r['id']):r for r in rows};ids=sorted({r['trial'] for r in rows});diff=[]
for arm in m.ARMS:
 for lang in ('pooled','en','fi'):
  a=new['groups'][arm+'/'+lang];b=old['groups'][arm+'/'+lang]
  for x,y in [('floor_return_patterns','patterns'),('floors_intersect_R','floors_intersect_R')]:
   if a[x]!=b[y]:diff.append({'arm':arm,'language':lang,'field':x,'ours':a[x],'archived':b[y]})
  n=a['n'];j=a['J5'];r=a['R'];c=a['C5'];cov=(c/n-j*r/n**2) if n else None
  if cov!=b['covariance']:diff.append({'arm':arm,'language':lang,'field':'covariance','ours':cov,'archived':b['covariance']})
  if a['odds_status']=='finite' and a['odds_ratio']!=b['odds_ratio']:diff.append({'arm':arm,'language':lang,'field':'odds_ratio'})
for left in ('DICE24','K0'):
 for lang in ('pooled','en','fi'):
  pairs=[(d[t,left],d[t,left+'_NULL']) for t in ids if lang=='pooled' or d[t,left]['language']==lang];counts=collections.Counter()
  def bit(v):return 'U' if v is None else str(int(v))
  def fmt(r):return ''.join(str(int(v)) for v in r['floors'])+'/'+r['region']+'/'+bit(r['early'])+bit(r['late'])
  for a,b in pairs:
   if a['C5']!=b['C5']:counts[('original_only' if a['C5'] else 'null_only')+':'+fmt(a)+'->'+fmt(b)]+=1
  expected=old['transitions'][left+'/'+lang]['corner_patterns']
  if dict(counts)!=expected:diff.append({'arm':left,'language':lang,'field':'corner_patterns','ours':dict(counts),'archived':expected})
m.dump(m.P/'CONTINUATION_634_COMPARISON.json',{'difference_count':len(diff),'differences':diff,'checked':'five-floor return patterns, floors intersect R, covariance, finite odds, corner pair patterns'})
if diff:
 p=m.P/'CONTINUATION_VALIDATION.json';v=json.loads(p.read_text());v['verdict']='DISCREPANCY';v['differences']+=diff;m.dump(p,v)
m.clock('continuation_634_comparison_checkpoint')
