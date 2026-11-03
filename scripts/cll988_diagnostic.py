"""Frozen true-keyword development diagnostic; no recovery-gate credit."""
from cll988_common import *
from cll988_search import *
from concurrent.futures import ThreadPoolExecutor
OLD=ROOT/'results/leading_free_naming_981_20261103/generated'
def main():
 clock('stage1_diagnostic_before');assert read(R/'CONTROLS988.json')['status']=='PASS'
 tasks=[]
 for i in range(4):
  ct=read(OLD/'inputs'/f'ladder2_{i}.json')['ciphertext'];crib=read(OLD/'inputs'/f'ladder2_{i}_cribs.json')['true'];ans=read(OLD/'answers'/f'ladder2_{i}.json')
  assert list(map(len,crib))==OPEN
  tasks.extend([dict(i=i,label='baseline',flags=0,original=True,ct=ct,crib=crib,w=ans['w']),dict(i=i,label='all',flags=31,original=False,ct=ct,crib=crib,w=ans['w'])])
 for label in ['a_forward','b_domains','c_shared','d_order','e_nogood']:
  for i in range(4):
   p=tasks[2*i];tasks.append(dict(p,label=label,flags=VARIANTS[label],original=False))
 write(R/'DIAGNOSTIC_SCHEDULE988.json',dict(cap_seconds=300,tasks=[dict(plant=p['i'],variant=p['label'],original=p['original'])for p in tasks],workers=2,scope='981 ladder2 true keyword supplied; no gate credit; diagnostic labels frozen in DEVELOPMENT_FREEZE988.json'))
 def run(p):return call(f"dev_{p['i']}_{p['label']}",p['ct'],p['crib'],300,dom=[[v]for v in p['w']],flags=p['flags'],original=p['original'])
 rows=[]
 with ThreadPoolExecutor(max_workers=2)as pool:
  for offset in range(0,len(tasks),2):
   batch=tasks[offset:offset+2];start=time.monotonic();futures=[pool.submit(run,p)for p in batch];out=[f.result()for f in futures]
   # Total elapsed already charged. Adding both call times minus batch elapsed
   # counts simultaneous worker occupancy conservatively without double idle.
   overlap=max(0,sum(s['wall_seconds']for s,h in out)-(time.monotonic()-start));append(G/'overlap.jsonl',dict(name='diagnostic_batch'+str(offset//2),seconds=overlap))
   for p,(s,h)in zip(batch,out):
    rows.append(dict(plant=p['i'],variant=p['label'],summary=s,witnesses=len(h)))
   write(R/'DIAGNOSTIC_PROGRESS988.json',dict(rows=rows,complete_calls=len(rows),total_calls=len(tasks)))
   clock('stage1_diagnostic_batch_checkpoint',batch=offset//2,complete_calls=len(rows))
 write(R/'DIAGNOSTIC_OUTPUT_SEAL988.json',dict(outputs={r['summary']['name']:r['summary']['output_sha256']for r in rows},before_comparison=True))
 comparison=[]
 for i in range(4):
  base=next(r['summary']for r in rows if r['plant']==i and r['variant']=='baseline');vv={}
  for r in rows:
   if r['plant']!=i:continue
   s=r['summary'];vv[r['variant']]=dict(nodes=s['nodes'],probe_nodes=s.get('probe_nodes',0),seconds=s['wall_seconds'],exhaustive=s['exhaustive'],status=s['status'],hits=s['hits'],main_node_ratio=base['nodes']/max(1,s['nodes']),all_work_node_ratio=base['nodes']/max(1,s['nodes']+s.get('probe_nodes',0)),ratio_is_lower_bound=not base['exhaustive'],cuts={k:s[k]for k in ['forward_cuts','domain_cuts','matching_cuts','probe_cuts','cache_hits']if k in s})
  comparison.append(dict(plant=i,variants=vv))
 passes=[r['variants']['all']['exhaustive']and r['variants']['all']['seconds']<60 for r in comparison]
 gain=all(r['variants']['all']['main_node_ratio']>=10 for r in comparison)
 label='LOOKAHEAD_NO_GAIN'if not any(passes)or not gain else'SUBTREE_CUT'if all(passes)else'SUBTREE_PARTIAL'
 write(R/'DIAGNOSTIC988.json',dict(label=label,exhaust_under60=passes,tenfold_main_nodes_all=gain,rows=comparison,raw_rows=rows,gate_credit=0))
 clock('stage1_checkpoint',label=label)
if __name__=='__main__':main()
