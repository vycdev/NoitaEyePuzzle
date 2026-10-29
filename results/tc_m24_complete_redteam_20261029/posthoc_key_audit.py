"""Supplemental late audit; does not modify or regrade frozen outputs."""
import json,sys,datetime,collections
from pathlib import Path
from scipy.stats import beta
O=Path(__file__).resolve().parent; G=O/'generated'
p=[json.loads(x) for x in (G/'main_packets.jsonl').open()];s=[json.loads(x) for x in (G/'main_scores.jsonl').open()]
def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
checked=[]
for i in list(range(0,32,2))+list(range(1,32,2)):
 q=p[i];k=q['key'];f=set(k['regionF']);n=set(k['regionN']); assert len(f)==41 and len(n)==42 and f.isdisjoint(n) and f|n==set(range(83));assert set(k['read'])<=f
 assert {k['deck'][x] for x in f}==set(k['favorites'])
 if q['level']==3:
  assert len(k['pairs'])==len(k['read']) and len(k['attempts'])==len(k['read'])
  for a,pairs in enumerate(k['pairs']):
   assert len(pairs)==24 and k['attempts'][a]>=1;T=list(range(83))
   for x,y in pairs:
    assert 0<=x<83 and 0<=y<83 and x!=y
    T[x],T[y]=T[y],T[x]
   assert [k['S'][t] for t in T]==k['actions'][a]
 checked.append({'id':q['id'],'trial':q['trial']})
structures={};books={}
for name in ['TC-m24-L3','UNIFORM-m24']:
 z=[x for x in s if x['id']==name];structures[name]={k:{'count':sum(x['hits'][k] is True for x in z),'exact_95':ci(sum(x['hits'][k] is True for x in z),len(z))} for k in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']};books[name]=dict(collections.Counter(str(x['book']['id']) for x in z))
(O/'POSTHOC_AUDIT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'label':'LATE supplemental analysis, does not regrade outputs or fix pre-draw rehearsal','status':'PASS','records':checked,'TC_transcripts_reconstructed':16,'uniform_control_action_permutations':'checked by frozen validator','structure_exact_intervals':structures,'book_counts':books},indent=2)+'\n')
