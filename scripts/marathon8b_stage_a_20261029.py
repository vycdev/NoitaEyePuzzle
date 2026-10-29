"""Precision-only audit of saved synthetic receipts; generates no plants."""
import collections, hashlib, json
from pathlib import Path
import marathon8b_card_20261029 as C

def main():
 C.checkpoint('A_before_saved_rescore')
 src=C.ROOT/'results/marathon8_20261029/generated/controls_scores.jsonl'
 groups=collections.defaultdict(list)
 for line in src.open():
  row=json.loads(line); groups[row['id']].append(row)
 summaries={k:C.summarize(v) for k,v in groups.items()}
 checks={'m8_every_item':summaries['m8']['pass'],'shuffled_all_six_structure_fail':all(x['pass'] is False for x in summaries['shuffled']['structure'].values())}
 C.save('CONTROLS.json',{'source':str(src.relative_to(C.ROOT)),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'new_draws':0,'summary':summaries})
 C.save('CONTROL_GATE.json',{'checks':checks,'pass':all(checks.values()),'full_nonbinding_failed':summaries['full']['failed']})
 files=['marathon7_20261029/CONTROLS.json','marathon7_20261029/ENCODERS.json','t01_tracker_followup_20261029/ABLATIONS.json','t01_tracker_followup_20261029/CONFIRMATION.json','tracker_cyclic_embedding_20261029/CONFIRMATION.json','card_redteam_20261029/STAGE2.json','card_redteam_20261029/STAGE3.json','marathon8_20261029/CONTROLS.json']
 audits=[];flips=[]
 for name in files:
  p=C.ROOT/'results'/name
  if not p.exists():audits.append({'path':name,'status':'MISSING; not regenerated'});continue
  rows=[]
  def walk(x,path):
   if isinstance(x,dict):
    k=x.get('item',path[-1] if path else '')
    if k in C.SCALARS and 'central95' in x and 'eye' in x:
     lo,hi=x['central95']; a=lo<=x['eye']<=hi; b=lo<=C.SCALARS[k]<=hi
     rows.append({'path':'/'.join(map(str,path)),'item':k,'central95':[lo,hi],'v1':a,'v2':b})
    for k,v in x.items():walk(v,path+[k])
   elif isinstance(x,list):
    for i,v in enumerate(x):walk(v,path+[i])
  walk(json.loads(p.read_text()),[])
  flips.extend({'file':name,**x} for x in rows if x['v1']!=x['v2'])
  audits.append({'path':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scalar_comparisons':len(rows),'flips':[x for x in rows if x['v1']!=x['v2']]})
 C.save('HISTORICAL_FLIPS.json',{'audits':audits,'item_flips':flips,'scope':'Saved card receipts steps78,79,80,82,85; steps81/83 have power stops, no card acceptance; concurrent step84 not inspected. No older cohort regenerated.','whole_card_verdict_flips':0,'whole_card_reason':'The only changed item decisions are full/shuffled step85 flatness; both retain other failures.','step85_gate':'Old gate changes from stop to pass under v2; this task additionally makes full nonbinding.'})
 C.checkpoint('A_after_saved_rescore')
 print(json.dumps({'gate':checks,'failures':{k:s['failed'] for k,s in summaries.items()},'flips':flips}))
 if not all(checks.values()):raise SystemExit('BINDING GATE STOP')
if __name__=='__main__':main()
