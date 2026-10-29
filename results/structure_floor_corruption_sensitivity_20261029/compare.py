import json,hashlib,datetime
from pathlib import Path
import study as S
seal=json.loads((S.O/'OUTPUT_SEAL.json').read_text())
for e in seal['files']:
 p=Path(e['path']);assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256']
old=S.rows(S.SRC/'main_v2_scores.jsonl');o={r['trial']:r for r in old if r['id']=='TB3'}
z=[v for v in S.rows(S.G/'main_observations.jsonl') if v['quota']==[0,1]]
fields=['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'];diff=[]
for v in z:
 a=v['score'];b=o[v['trial']]
 for k in fields:
  if a[k]!=b[k]:diff.append({'trial':v['trial'],'field':k,'recomputed':a[k],'saved':b[k]})
S.dump(S.O/'P0_COMPARISON.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':len(z),'fields':fields,'differences':diff,'status':'PASS' if not diff else 'DIFFERENCES'})
print('p0 differences',len(diff))
