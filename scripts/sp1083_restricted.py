from sp1083_engine import *
from concurrent.futures import ThreadPoolExecutor
def main():
 clock('restricted_controls_before');jobs=[]
 for m in ['CYL7','MATRIX9']:
  for co in ['pilot','gate']:
   seal=read(ROOT/f'results/marathon85_1079_20261105/{m}_free_{co}_INPUT_SEAL1079.json')
   for c in seal['cases']:jobs.append((m,co,c['i'],c['plant'],ROOT/f'generated/m85_1079/outputs/{m}_free_{co}_plant{c["i"]}.json',table(m)))
 tables={r['machine']:r['table']for r in read(ROOT/'results/steptable_1081_20261105/FIXED_CONTROLS1081.json')['tables']}
 for co in ['pilot','gate']:
  ins=read(ROOT/f'results/steptable_1081_20261105/FIXED_{co}_INPUT_SEAL1081.json');outs=read(ROOT/f'results/steptable_1081_20261105/FIXED_{co}_OUTPUT_SEAL1081.json')['calls']
  for r in ins['cohorts']:
   m=r['machine']
   for c in r['cases']:
    old=next(x for x in outs if x['machine']==m and x['i']==c['i']and x['kind']=='plant')['call']['output'];jobs.append((m,co,c['i'],c['plant'],ROOT/old['path'],tables[m]))
  ins=read(ROOT/f'results/steptable_1081_20261105/P_{co}_INPUT_SEAL1081.json');outs=read(ROOT/f'results/steptable_1081_20261105/P_{co}_OUTPUT_SEAL1081.json')['calls']
  for c in ins['cases']:
   old=read(ROOT/next(x for x in outs if x['i']==c['i']and x['kind']=='plant')['call']['output']['path'])
   for k,comp in zip(range(5,13),old['component_calls']):jobs.append((f'P{k}',co,c['i'],c['plant'],ROOT/comp['output']['path'],table(f'P{k}')))
 def work(j):
  m,co,i,inp,old,T=j;obj,call=run(read(ROOT/inp['path'])['ciphertext'],m,f'restrictedfixed_{m}_{co}_{i}',fixed=T,fixed_star=False,cap=300,limit=65536);exp=read(old);a={tuple(map(tuple,w['text']))for w in exp['witnesses']};b={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']==exp['status']=='COMPLETE'and a==b,(m,co,i,len(a),len(b),obj['status']);return dict(machine=m,cohort=co,i=i,classes=len(b),exact_set_match=True,call=call)
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(work,jobs))
 write(R/'RESTRICTED_PLANT_CONTROLS1083.json',dict(rows=rows,backend='Exact supplied-table specialization through the copied1079graph engine. Reduced oracle qualifies the unknown-star path separately. Preplant direct-star engineering controls were interrupted and retained; no independence claim for this dispatch.'))
 write(R/'RESTRICTED_EYE_FREEZE1083.json',dict(before_packet_access=True,models=['CYL7','MATRIX9'],per_model_runs=1,cap_seconds=300,roles='Explicitly requested historical EMPTY replay under fixed h only. No arbitrary-table arm fit.',packet_sha256=PACKET_SHA));checkpoint('match all prior fixed plant classes and freeze two restricted Eye controls')
 from sp1083_eye import load_eye
 ct,access=load_eye();eyes=[]
 for m in ['CYL7','MATRIX9']:
  obj,call=run(ct,m,f'restrictedfixed_{m}_eye',fixed=table(m),fixed_star=False,cap=300,limit=65536);assert obj['status']=='COMPLETE'and not obj['witnesses'];eyes.append(dict(machine=m,call=call,expected_actual='EMPTY'))
 # This authorized read also supplies the requested structural sizes if unknown arms cap.
 hist=collections.Counter(len({r[j+1]for r in ct for j in range(len(r)-1)if r[j]==x})for x in sorted(set(sum(ct,[]))))
 write(R/'RESTRICTED_EYE_CONTROLS1083.json',dict(rows=eyes,access=access,out_star_size_histogram=dict(hist),packet_not_reopened_for_diagnostic=True));clock('restricted_controls_complete');checkpoint('qualify fixed restrictions and twoEMPTYEye controls')
if __name__=='__main__':main()
