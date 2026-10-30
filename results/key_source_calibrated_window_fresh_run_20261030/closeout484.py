import csv,hashlib,json
from pathlib import Path
O=Path(__file__).resolve().parent; G=O/'factory/results/key_source_two_lever_corner_20261030/generated'
for stage in ('pilot','main'):
 qs=[json.loads(x) for x in (G/stage/'packets.jsonl').read_text().splitlines()];ss=[json.loads(x) for x in (G/stage/'scores.jsonl').read_text().splitlines()]
 with (O/(stage.upper()+'_GROUPS.csv')).open('w',newline='') as f:
  cols=['id','trial','language','control','source_hash','base_source_hash','key_hash','null_receipt_sha256','S2','E8','joint','closure_status','triangle_failures','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','corner','hazard_1_4_events','hazard_1_4_risk','hazard_5_8_events','hazard_5_8_risk'];w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
  for q,s in zip(qs,ss):
   x={k:s.get(k,q.get(k)) for k in cols};x['corner']=s['E8'] is not None and s['E8']<=.227 and 55<=s['S2']<=80 and s['joint'] is True
   x['null_receipt_sha256']=hashlib.sha256(json.dumps(q['null_receipt'],sort_keys=True,separators=(',',':')).encode()).hexdigest() if q['control'] else ''
   for start,end in ((0,4),(4,8)):
    label='1_4' if start==0 else '5_8';x['hazard_'+label+'_events']=sum(s['first_returns']['events'][start:end]);x['hazard_'+label+'_risk']=sum(s['first_returns']['risk'][start:end])
   w.writerow(x)
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  b=p.read_bytes();manifest.append({'path':str(p.relative_to(O)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(O/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':manifest},indent=2)+'\n')
print('manifest files',len(manifest))
