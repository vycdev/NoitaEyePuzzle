#!/usr/bin/env python3
"""Post-seal descriptive closeout, identity reconciliation and bulk delivery."""
import collections,datetime,hashlib,json,shutil
from fractions import Fraction
from pathlib import Path
R=Path('results/saved_fork_history_informed_completion_20261029');G=R/'generated';H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/saved_lag_hump_census_20261029/generated/continuation/census.jsonl')
def fh(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):n+=len(b);h.update(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def frac(x):return Fraction(x[0],x[1])
tablepath=R/'TABLES.json' if (R/'TABLES.json').exists() else G/'TABLES.json'
tables=json.load(open(tablepath));pooled=[r for r in tables if r['language']=='all'];assert len(pooled)==20
summary={}
for k in ('4','8','16','32'):
 values=[(frac(r['full_k'][k]['packet_median']),r['cohort']) for r in pooled];ranks=[frac(x) for r in pooled for x in r['full_k'][k]['packet_rank_range']]
 summary[k]={'cohort_packet_median_min':float(min(values)[0]),'cohort_packet_median_max':float(max(values)[0]),'cohort_at_min':min(values)[1],'cohort_at_max':max(values)[1], 'packet_mean_min':float(min(ranks)),'packet_mean_max':float(max(ranks)),'pair_sum':sum(r['full_k'][k]['pair_sum'] for r in pooled),'pair_valid':sum(r['full_k'][k]['pair_valid'] for r in pooled)}
packet_sums=[]
for row in tables:
 entry={'cohort':row['cohort'],'language':row['language']}
 for field in ('post_detail','including_fork_detail'):
  entry[field]={}
  for k in ('4','8','16','32'):
   z=row[field][k];val=frac(z['packet_mean'])*z['packet_valid'] if z['packet_valid'] else None
   entry[field][k]={'packet_count':z['packet_valid'],'packet_sum':[val.numerator,val.denominator] if val is not None else None}
 packet_sums.append(entry)
dump(G/'PACKET_SUMS.json',packet_sums)
reference={}
for line in open(H):
 x=json.loads(line)
 if '_footer' not in x:reference[x['uid']]=x
mismatch=[];cnt=collections.Counter();clock_ends=collections.Counter();n=0
with open(G/'ROWS.jsonl') as f:
 for line in f:
  r=json.loads(line)
  if '_footer' in r:continue
  i=r['identity'];old=reference[i['uid']];n+=1
  for a,b in [('cohort','cohort'),('trial','trial'),('language','language'),('book','book'),('producer_key_hash','key_hash'),('producer_source_hash','source_hash'),('baseline_source_hash','baseline_source_hash'),('source_trial','source_trial'),('key_trial','key_trial')]:
   if i.get(a)!=old.get(b):mismatch.append({'uid':i['uid'],'field':a,'current':i.get(a),'historical':old.get(b)})
  for p in r['pairs']:
   if p['bins'] is None:continue
   source=sum(z[2] for z in p['bins']);cipher=sum(p['lag_opportunities'])
   for k in (4,8,16,32,64):
    v=('source_and_cipher' if source<k and cipher<k else 'source_only' if source<k else 'cipher_only' if cipher<k else 'available')
    clock_ends[(str(k),v)]+=1
  cnt[i['cohort']]+=1
assert n==3456 and len(reference)==3456
dump(R/'IDENTITY_COMPARISON_263.json',{'rows':n,'field_discrepancies':mismatch,'scope':'post-seal saved 263 identities; shared producer lineage means this is not an independent draw audit'})
dump(R/'HISTORY_SUMMARY.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cohort_pooled_median_and_packet_extrema':summary,'lag_availability':{k:{status:clock_ends[(k,status)] for status in ('available','source_only','cipher_only','source_and_cipher')} for k in ('4','8','16','32','64')},'identity_discrepancies':len(mismatch)})
print(json.dumps(json.load(open(R/'HISTORY_SUMMARY.json')),indent=2))
