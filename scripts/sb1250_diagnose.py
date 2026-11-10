"""One post-answer failure table; no tuning or regrading of sealed pilots."""
import time as _diagnostic_time
_ENTRY=_diagnostic_time.monotonic()
from sb1250_solver import *
def basescore(B,eqs,s):
 weights={}
 for w,x,y,*_ in eqs:
  if 0<len(w)<=48:weights[len(w),x,y]=math.exp(-max(0,s-1)*len(w)/len(B))
 total=0
 for(d,x,y),weight in weights.items():
  v=x
  for _ in range(d):v=B[v]
  if v==y:total+=weight
 return total
def support_greedy(B,eqs,s,truth):
 clauses=set()
 for word,x,y,*_ in eqs:
  v=x;route=[]
  for z in word:route.append((z,v));v=B[v]
  if v!=y:clauses.add(tuple(sorted(set(route))))
 uncovered=list(clauses);selected=set();per=collections.Counter()
 while uncovered:
  counts=collections.Counter(cell for route in uncovered for cell in route if per[cell[0]]<s and cell not in selected)
  if not counts:break
  pick=min(counts,key=lambda v:(-counts[v],v));selected.add(pick);per[pick[0]]+=1;uncovered=[r for r in uncovered if pick not in r]
 actual={(z,i)for z,row in enumerate(truth)for i,v in enumerate(row)if i!=v};correct=len(selected&actual)
 return dict(selected=len(selected),true_active=len(actual),correct=correct,precision=correct/max(1,len(selected)),recall=correct/max(1,len(actual)),failed_base_equations=len(clauses),uncovered_hitting_clauses=len(uncovered),qualification='Greedy necessary first-divergence hitting sets; not certified supports or a new solver.')
def child(ip,op,seconds):
 d=read(ip);p=d['packet'];start=_ENTRY;eqs=equations(p);m=Completion(p,d['base'],eqs,fixed=True)
 if d['mode']=='B_and_support':
  for z,row in enumerate(d['support']):
   for i,moved in enumerate(row):m.m.Add(m.S[z][i]==int(moved))
 for e in eqs:m.add(e)
 setup=time.monotonic()-start;left=seconds-setup-2
 if left<=0:r=dict(status='BUILD_TIME_CAP',seconds=time.monotonic()-start);k=None
 else:k,r=m.solve(left)
 valid=k is not None and verify(p,k);write(op,dict(valid=bool(valid),setup_seconds=setup,seconds=time.monotonic()-start,receipt=r,key=k if valid else None))
def main():
 clock('stage4_failure_diagnostic');ladder=read(R/'EXACT_LADDER1250.json');assert ladder['s_star_K']is None;assert (R/'EXACT_SEAL_pilot2.json').exists();rows=[]
 for i in range(2):
  tag=f'exact_pilot_s2_{i}';p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));o=read(G/'outputs'/(tag+'.json'));B=o['robust']['B'];eqs=equations(p);truth=a['key'];oracles={}
  for mode,cap in[('B_only',120),('B_and_support',30)]:
   clock('before_diagnostic_'+tag+'_'+mode);ip=G/'inputs'/('diagnostic_'+tag+'_'+mode+'.json');op=G/'outputs'/('diagnostic_'+tag+'_'+mode+'.json');assert not op.exists();write(ip,dict(packet=p,base=truth['B'],mode=mode,support=[[i!=v for i,v in enumerate(row)]for row in truth['T']]));start=time.monotonic();log=G/'outputs'/(op.stem+'.log')
   with log.open('wb')as f:
    c=subprocess.Popen([PY,'-B',__file__,'child',str(ip),str(op),str(cap)],stdout=f,stderr=subprocess.STDOUT)
    try:code=c.wait(timeout=cap)
    except subprocess.TimeoutExpired:c.kill();code=c.wait();write(op,dict(valid=False,status='CAPPED',seconds=time.monotonic()-start))
   if not op.exists():write(op,dict(valid=False,status='ERROR',returncode=code,seconds=time.monotonic()-start))
   r=read(op);oracles[mode]=dict(valid=r['valid'],status=r.get('status',r.get('receipt',{}).get('status')),seconds=r['seconds'],setup_seconds=r.get('setup_seconds'),pid=c.pid,returncode=code,reaped=True,output=pin(op))
  rows.append(dict(tag=tag,language=a['language'],s=2,base_correct_rows=sum(x==y for x,y in zip(B,truth['B'])),n=83,estimated_consensus=basescore(B,eqs,2),planted_consensus=basescore(truth['B'],eqs,2),estimated_base_support=support_greedy(B,eqs,2,truth['T']),planted_base_support=support_greedy(truth['B'],eqs,2,truth['T']),production_stages=o['stages'],oracles=oracles))
 dump('DIAGNOSTIC1250',dict(utc=utc(),rows=rows,scope='Post-answer table only, same two failed s2 pilot packets. Supplied-base and supplied-support calls diagnose search bottlenecks; no fresh validation, recovery power or regrading. Matching plantedB is descriptive, not required for an equivalent legal completion.'))
 clock('stage4_failure_table_complete');checkpoint('post-answer base support completion failure table')
if __name__=='__main__':
 if len(sys.argv)>1:child(sys.argv[2],sys.argv[3],float(sys.argv[4]))
 else:main()
