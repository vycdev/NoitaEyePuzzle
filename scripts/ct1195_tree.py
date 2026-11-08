"""A prefix tree for the shared opening; only exact UNSAT prunes a node."""
from ct1195_common import *
from ct1195_controls import prefix_crib

@lru_cache(None)
def order_data():return read(R/'LETTER_ORDER1195.json')

def order_score(p):
 x=order_data();u=x['unigram_counts'];b=x['bigram_counts'];s=0.
 for i,a in enumerate(p):
  counts=u if not i else b[p[i-1]];s+=math.log((counts[a]+1)/(sum(counts)+27))
 return s

def candidates(frontier,A=27):
 return sorted([p+(a,) for p in frontier for a in range(A)],key=lambda p:(-order_score(p),p))

def run_tree(ct,tag,settings,budget,true=None,state=None,max_depth=12):
 start=time.monotonic();state=state or dict(frontier=[[]],depth=0,levels=[],full_SATs=[],beam=False,discarded=0)
 frontier=[tuple(p) for p in state['frontier']];m=host('LP');charged=0.
 for k in range(state['depth']+1,max_depth+1):
  cap=settings['caps'][str(k)];ee=candidates(frontier);rows=[];survivors=[];interrupted=False
  for z,p in enumerate(ee):
   if max(time.monotonic()-start,charged)+cap+.6>budget:interrupted=True;break
   r=call(dict(model=m,ct=ct,crib=prefix_crib(ct,p),engine=settings['engine'],lookahead=2),cap,f'{tag}_d{k}_{z}')
   charged+=r['monitor']['seconds']+.1
   rows.append(dict(prefix=list(p),status=r['status'],seconds=r['monitor']['seconds'],solver_seconds=r.get('seconds'),output=r['output'],seal=f'SEAL_{tag}_d{k}_{z}.json'))
   if r['status']!='UNSAT':survivors.append(p)
   if r['status']=='SAT' and k>=12:state['full_SATs'].append(rows[-1])
   if z%10==0:write(G/f'outputs/tree_progress_{tag}.json',dict(depth=k,processed=len(rows),total=len(ee),elapsed=time.monotonic()-start,counts=dict(collections.Counter(v['status'] for v in rows))))
  counts=dict(collections.Counter(v['status'] for v in rows));timings=[v['seconds'] for v in rows];unrun=len(ee)-len(rows)
  width=settings.get('F_MAX');kept=survivors
  if width and len(survivors)>width:
   kept=sorted(survivors,key=lambda p:(-order_score(p),p))[:width];state['beam']=True;state['discarded']+=len(survivors)-len(kept)
  level=dict(depth=k,input_frontier=len(frontier),candidate_prefixes=len(ee),evaluated=len(rows),UNSAT=counts.get('UNSAT',0),SAT=counts.get('SAT',0),CAPPED=counts.get('CAPPED',0),unrun=unrun,nonrefuted_evaluated=len(survivors),retained_frontier=len(kept),beam_dropped=len(survivors)-len(kept),median_seconds=statistics.median(timings) if timings else None,max_seconds=max(timings) if timings else None,RESOLVED=not unrun and not counts.get('CAPPED',0),exact_legal_prefix_count=counts.get('SAT',0) if not unrun and not counts.get('CAPPED',0) else None,legal_prefix_bounds=[counts.get('SAT',0),len(survivors)+unrun],true_not_proved_dead=None if true is None else (list(true[:k]) not in [v['prefix'] for v in rows if v['status']=='UNSAT']),true_retained=None if true is None else tuple(true[:k]) in kept,rows=rows)
  state['levels'].append(level);state['frontier']=[list(p) for p in kept];state['depth']=k;state['elapsed']=time.monotonic()-start;state['incomplete_depth']=k if interrupted else None
  write(R/f'TREE_{tag}.json',state);clock('tree_depth',tag=tag,depth=k,frontier=len(kept),counts=counts,unrun=unrun,beam=state['beam'])
  if interrupted or not kept:break
  frontier=kept
 return state

if __name__=='__main__':
 x=read(sys.argv[1]);write(sys.argv[2],run_tree(**x))
