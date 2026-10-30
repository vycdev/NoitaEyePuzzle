#!/Users/vycdev/eyeloop/venv/bin/python
"""Authenticate producer streams, load only the fixed selected observations."""
import json,hashlib,time,re,math
import pipeline as P
from pathlib import Path
start=time.monotonic();out=P.OUT;root=P.L3/'results/marathon22_s2_late_returns_20261030';gen=out/'generated';own=gen/'main';other=gen/'main_rebuilt'
files=['trials.json','bases.jsonl','originals.jsonl','packets.jsonl','scores.jsonl','tables.json','report.md'];same={n:(own/n).read_bytes()==(other/n).read_bytes() for n in files};assert all(same.values())
trials=json.loads((own/'trials.json').read_text());allowed={(a+s,t) for a in P.ARMS for s in ('','_NULL') for t in trials};manifest=json.loads((root/'GENERATED_MANIFEST.json').read_text())['files']
def selected(name):
 path=root/'generated'/name; m=next(x for x in manifest if x['path'].endswith('/generated/'+name));h=hashlib.sha256();size=0
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk);size+=len(chunk)
 assert (size,h.hexdigest())==(m['bytes'],m['sha256']); records={}
 with path.open() as f:
  for line in f:
   mid=re.search(r'"id":"(LF4|TC4)(_NULL)?"',line);mt=re.search(r'"trial":(\d+)',line)
   if not mid or not mt:continue
   key=(mid.group(1)+(mid.group(2) or ''),int(mt.group(1)))
   if key in allowed:
    z=json.loads(line); assert (z['id'],z['trial'])==key and key not in records;records[key]=z
 assert set(records)==allowed,(name,len(records));return records
rp=selected('main_packets.jsonl');rs=selected('main_scores.jsonl');ours={(q['id'],q['trial']):q for q in P.rows(own/'packets.jsonl')};scores={(q['id'],q['trial']):q for q in P.rows(own/'scores.jsonl')};diff=[];exact=0; max_float=0.;float_count=0

def ck(key,field,a,b):
 global exact
 if a!=b:
  detail={'id':key[0],'trial':key[1],'field':field}
  if field=='ciphertext':
   for i,(x,y) in enumerate(zip(a,b)):
    for t,(v,w) in enumerate(zip(x,y)):
     if v!=w:detail.update(body=i,position=t,ours=v,producer=w,our_previous=x[max(0,t-2):t],producer_previous=y[max(0,t-2):t]);break
    if 'body' in detail:break
  else:detail.update(ours=str(a)[:180],producer=str(b)[:180])
  diff.append(detail)
 else:exact+=1
for key,q in ours.items():
 p=rp[key];s=scores[key];z=rs[key]
 for field,x,y in [('ciphertext',q['S'],p['S']),('detected_passages',q['H'],p['H']),('language',q['language'],p['language']),('book',q['book'],p['book'])]:ck(key,field,x,y)
 if not q['control']:
  k=p['key'];c=q['core'];ck(key,'source_tokens',q['pt'],p['pt'])
  for field,x,y in [('deck',q['deck'],k['deck']),('read',q['read'],k['read']),('shuffle',q['shuffle'],k['S']),('tapes', [t[:(8 if key[0]=='LF4' else 4)] for t in q['tapes']],k['tapes']),('core_tapes',q['tapes'],k['core_pairs']),('actions',q['actions'],k['actions']),('guards',q['guards'],[x['guards'] for x in p['trace']])]:ck(key,field,x,y)
  ck(key,'core_fields',{a:v for a,v in c.items() if a not in ('id','H','actions')},{a:k[a] for a in c if a not in ('id','H','actions')})
 else:
  ck(key,'null_receipt',q['null_receipt'],p['null_receipt']);P.nullcheck(p,rp[p['parent_id'],key[1]])
 for field in ('lag_counts','opportunities','counts','bin_opportunities','S2','hits','joint','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles','corner','triple','onset','onset_134','onset_exact','shape_inside','onset_shape','P8','median_onset','pairs_with_returns'):
  ck(key,'score.'+field,s[field],z[field])
 for field in ('E8','flatness','b','bc','T_b','T_bc','EW_b','C6','D66'):
  a,b=s[field],z[field]
  if a is None or b is None:ck(key,'scalar.'+field,a,b)
  else:
   e=abs(a-b);max_float=max(max_float,e);float_count+=1
   if e>1e-8:diff.append({'id':key[0],'trial':key[1],'field':field,'ours':a,'producer':b,'abs_diff':e})
 for i,field in enumerate(P.C.MARGINAL_NAMES):
  a,b=s['marginals'][i],z[field]
  if a is None or b is None:ck(key,'scalar.'+field,a,b)
  else:
   e=abs(a-b);max_float=max(max_float,e);float_count+=1
   if e>1e-8:diff.append({'id':key[0],'trial':key[1],'field':field,'ours':a,'producer':b,'abs_diff':e})
producer_table=P.table(list(rs.values()));own_table=P.table(list(scores.values()));ck(('all',0),'subset_table',own_table,producer_table)
result={'status':'MATCH' if not diff else 'DISCREPANCY','selected_groups':16,'observations':len(ours),'exact_field_comparisons':exact,'floating_comparisons':float_count,'absolute_tolerance':1e-8,'maximum_float_abs_difference':max_float,'differences':diff,'producer_subset_table':producer_table,'reconstruction_byte_identity':same,'comparison_seconds':time.monotonic()-start,'producer_stream_manifest_authenticated':True}
P.write(out/'COMPARISON.json',result);print(json.dumps(result,indent=2))
