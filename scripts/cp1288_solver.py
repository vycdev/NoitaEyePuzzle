"""Legal-move rounding and moved-row-guided exact practice-puzzle completion."""
from cp1288_puzzle import *
from cp1288_baseline import relax as baseline_relax
def relax(p,*args,**kwargs):
 if p.get('method','baseline')=='baseline':return baseline_relax(p,*args,**kwargs)
 from cp1288_soft import relax as fixed_relax
 return fixed_relax(p,*args,**kwargs)
import numpy as np,heapq
from threading import Timer
from cp1288_sat import MatrixWords,Cap
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128

def local_legal(row,j,rs):
 return (j!=0 or row==list(range(len(row)))) and all((row[r]+1)%len(row)!=rs[j] for r in rs)

def legacy_candidates(prob,j,rs,limit=RANK,exhaustive=False):
 """Best summed-log legal moves in a declared sparse candidate pool.

Real off-diagonal row maxima >=.01 select vertices, capped at16. To make
partially seen swaps legally completable, pad to8 by the strongest remaining
row maxima, also adding selected rows' strongest off-diagonal targets. This
is a heuristic support restriction; SAT never receives it as a hard domain.
 """
 n=len(prob);log=np.log(np.maximum(prob,1e-250));diag=np.diag(log);gain=log-diag[:,None];off=prob.copy();np.fill_diagonal(off,0);strength=off.max(axis=1);order=sorted(range(n),key=lambda i:(-float(strength[i]),i))
 active=[i for i in order if strength[i]>=MASS][:MAX_ROWS];vertices=set(active)
 for i in active:vertices.add(int(np.argmax(off[i])))
 # Padding is only needed when there is evidence of a move. Unused actions
 # round to identity; exact replay permits equivalent unused-key choices.
 if active:
  for i in order:
   if len(vertices)>=MIN_ROWS:break
   vertices.add(i)
 pool=list(range(n)) if exhaustive else sorted(vertices,key=lambda i:(-float(strength[i]),i))[:MAX_ROWS]
 pool=sorted(pool);heap=[];allmoves=[];base=float(diag.sum());examined=0
 def offer(edges):
  nonlocal examined
  row=list(range(n))
  for u,v in edges:row[u]=v
  if not local_legal(row,j,rs):return
  examined+=1;score=base+sum(float(gain[u,v]) for u,v in edges);entry=(score,tuple(row))
  if limit is None:allmoves.append(entry)
  elif len(heap)<limit:heapq.heappush(heap,entry)
  elif entry>heap[0]:heapq.heapreplace(heap,entry)
 offer([])
 if j:
  for x,y,z in itertools.combinations(pool,3):
   offer([(x,y),(y,z),(z,x)]);offer([(x,z),(z,y),(y,x)])
  for x,y,z,w in itertools.combinations(pool,4):
   for a,b,c,d in ((x,y,z,w),(x,z,y,w),(x,w,y,z)):offer([(a,b),(b,a),(c,d),(d,c)])
 got=sorted(allmoves if limit is None else heap,reverse=True)
 return [dict(score=s,row=list(row)) for s,row in got],dict(letter=j,real_mass_rows=active,pool=pool,legal_candidates_scored=examined,retained=len(got))


from scipy.optimize import linear_sum_assignment

def murty(cost,limit):
 """Exact k-best restricted assignments, disjoint Murty partitions."""
 m=len(cost);heap=[];serial=itertools.count();solved=0
 def offer(fixed,banned):
  nonlocal solved
  z=cost.copy()
  for r,c in banned:z[r,c]=np.inf
  for r,c in fixed.items():z[r,:]=np.inf;z[r,c]=cost[r,c]
  for r,c in fixed.items():
   for rr in range(m):
    if rr!=r:z[rr,c]=np.inf
  try:rr,cc=linear_sum_assignment(z)
  except ValueError:return
  if not np.isfinite(z[rr,cc]).all():return
  solved+=1;assignment=tuple(map(int,cc));heapq.heappush(heap,(float(z[rr,cc].sum()),next(serial),assignment,dict(fixed),frozenset(banned)))
 offer({},set());out=[];seen=set()
 while heap and (limit is None or len(out)<limit):
  value,_,assignment,fixed,banned=heapq.heappop(heap)
  if assignment not in seen:seen.add(assignment);out.append((value,assignment))
  prefix=dict(fixed)
  for r in range(m):
   if r in fixed:continue
   offer(prefix,set(banned)|{(r,assignment[r])});prefix[r]=assignment[r]
 return out,solved

def candidates(prob,j,rs,limit=RANK,exhaustive=False,support=4,legacy=False):
 if legacy:return legacy_candidates(prob,j,rs,limit,exhaustive)
 n=len(prob);log=np.log(np.maximum(prob,1e-250));mass=1-np.diag(prob);order=sorted(range(n),key=lambda r:(-float(mass[r]),r));selected=[r for r in order if mass[r]>=MASS]
 if j==0:return [dict(score=float(np.trace(log)),row=list(range(n)))],dict(letter=j,pool=[],real_mass_rows=[],retained=1)
 pools=[list(v) for v in itertools.combinations(range(n),support)] if exhaustive else [sorted((selected+[r for r in order if r not in selected])[:support])]
 entries=[];solved=0
 for pool in pools:
  z=-log[np.ix_(pool,pool)].copy()
  for i,r in enumerate(pool):
   for h,v in enumerate(pool):
    if r==v or (r in rs and (v+1)%n==rs[j]):z[i,h]=np.inf
  got,count=murty(z,limit);solved+=count;base=float(sum(log[r,r] for r in range(n) if r not in pool))
  for value,assignment in got:
   row=list(range(n))
   for r,h in zip(pool,assignment):row[r]=pool[h]
   assert model.wide_local(row,j,rs,support)
   entries.append(dict(score=base-value,row=row))
 entries=sorted(entries,key=lambda z:(z['score'],z['row']),reverse=True)
 if limit is not None:entries=entries[:limit]
 # A failed restricted assignment leaves SAT free of these heuristic rows.
 if not entries:entries=[dict(score=-1e300,row=list(range(n)),invalid_fallback=True)]
 return entries,dict(letter=j,real_mass_rows=selected,pool=pools[0] if not exhaustive else None,pool_count=len(pools),assignments_solved=solved,retained=len(entries),threshold=MASS,restricted_assignment_feasible=not entries[0].get('invalid_fallback',False))

def replay(p,T,q=None):
 if q is None:q=p.get('fixed_q')
 if q is None or any(v is None for rr in p['crib'] for v in rr):return None
 key=dict(T=T,q=q,plaintext=p['crib'])
 try:model.verify(p,key)
 except (AssertionError,ValueError,TypeError):return None
 return key

def round_tables(p,probs,output):
 n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));unknown=sorted(set(range(a))-set(fixed));choices={};meta=[]
 for j in unknown:choices[j],m=candidates(probs[j],j,rs,support=p.get('support',4),legacy=p.get('legacy',False));meta.append(m)
 T=[fixed[j] if j in fixed else choices[j][0]['row'] for j in range(a)];key=replay(p,T);checks=1
 diagnostic=dict(letters=meta,top_choices={str(j):v for j,v in choices.items()},best_T=T,initial_replay=bool(key),beam_width=BEAM,top_r=RANK)
 write(str(output)+'.round.json',diagnostic)
 if key:return key,dict(stage='round',replay_checks=checks,**diagnostic)
 if not unknown:return None,dict(stage='round_reject',replay_checks=checks,**diagnostic)
 # Best-first bounded beam of complete combinations by summed log score.
 initial=tuple(0 for _ in unknown);score=lambda inds:sum(choices[j][i]['score'] for j,i in zip(unknown,inds));heap=[(-score(initial),initial)];seen={initial};beam=[]
 while heap and checks<BEAM:
  neg,inds=heapq.heappop(heap)
  if inds!=initial:
   TT=[r[:] for r in T]
   for j,i in zip(unknown,inds):TT[j]=choices[j][i]['row']
   checks+=1;key=replay(p,TT);beam.append(dict(indices=inds,score=-neg,certified=bool(key)))
   if key:break
  for ix,j in enumerate(unknown):
   if inds[ix]+1>=len(choices[j]):continue
   nxt=list(inds);nxt[ix]+=1;nxt=tuple(nxt)
   if nxt not in seen:seen.add(nxt);heapq.heappush(heap,(-score(nxt),nxt))
 diagnostic.update(beam=beam,beam_exhausted=not heap,beam_replay_checks=checks);write(str(output)+'.round.json',diagnostic)
 return key,dict(stage='beam' if key else 'SAT_needed',replay_checks=checks,**diagnostic)

def exact(p,output,probs,rounded):
 w=MatrixWords(p,output);active=[];released=[];status='CAPPED';reason='TIME_LIMIT';initial=[];timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
 try:
  if not w.setup():status='UNSAT';reason='EXACT_INITIAL_CONTRADICTION';w.complete=True
  else:
   # Additional candidate-domain units retain the pinned exact W(s) law.
   for name,pool in p.get('candidate_supports',{}).items():
    j=int(name);pool=set(pool)
    for r in range(w.n):
     if r not in pool:w.clause(w.action[j][r][r])
     else:
      for v in range(w.n):
       if v not in pool:w.clause(-w.action[j][r][v])
   if probs is not None:
    # Whole-move proposals supply moved rows first; no identity-row assumptions.
    for j in sorted(set(range(w.a))-set(w.literal_T)):
     row=rounded['best_T'][j]
     for r,v in enumerate(row):
      if v==r:continue
      lit=w.action[j][r][v]
      if abs(lit)==w.true:continue
      active.append(dict(letter=j,row=r,value=v,lit=lit,confidence=float(probs[j,r,v]),margin=float(probs[j,r,v]-probs[j,r,r])))
    active=sorted(active,key=lambda z:(-z['confidence'],-z['margin'],z['letter'],z['row']))[:MAX_ASSUMPTIONS];initial=[{k:v for k,v in z.items() if k!='lit'} for z in active]
   w.progress('setup_done')
   while True:
    w.checktime();assumptions=[z['lit'] for z in active];ok=w.s.solve_limited(assumptions=assumptions,expect_interrupt=True);w.rounds+=1
    if ok is None:raise Cap('SAT_TIME_LIMIT')
    if not ok:
     if active:
      core=set(w.s.get_core() or assumptions);hits=[z for z in active if z['lit'] in core]
      if hits:
       worst=min(hits,key=lambda z:(z['confidence'],z['margin'],z['letter'],z['row']));active.remove(worst);released.append(dict(core_size=len(core),row={k:v for k,v in worst.items() if k!='lit'}));continue
     status='UNSAT';reason='EXACT_BASE_UNSAT';w.complete=True;break
    sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
    if w.gate_refine(sm,T):continue
    bad=w.scalar_conflicts(T,q,pt)
    if bad:
     new=[c for c in bad if (c[1],c[0]) not in w.active_obs];assert new,'ACTIVE_PRODUCT_CONTRADICTION'
     for c in new[:p.get('products_per_round',4)]:w.product(c[1],c[0])
     continue
    key=dict(T=T,q=q,plaintext=pt);model.verify(p,key);w.checktime();w.keys.append(key);status='SAT';reason='INDEPENDENT_PHYSICAL_AND_PULL_REPLAY';break
 except Cap as e:reason=str(e)
 finally:w.search_stopped=w.elapsed();timer.cancel();w.progress('finished');w.s.delete()
 return dict(status=status,reason=reason,keys=w.keys,complete=w.complete,seconds=w.elapsed(),progress=w.progress_data,assumptions=dict(initial=initial,remaining=len(active),released=released,identity_rows=0))

def solve(p,output):
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);unknown=set(range(a))-{int(k) for k in p.get('fixed_actions',{})}-{0};meta=None;rounded={};probs=None
 # T/partial rungs cannot use1254's fixed-name/full-text smoother. They use
 # the same pinned1245 exact rung and complete no guessed missing data.
 if 'fixed_q' in p and all(v is not None for rr in p['crib'] for v in rr):
  if unknown:
   if 'oracle_tables' in p:
    probs=np.eye(n)[np.asarray(p['oracle_tables'])];meta=dict(seconds=0.,iterations=0,oracle='Move tables supplied only to converter')
   else:probs,meta=relax(p,min(120.,p['cap']*.4),seed=p.get('soft_seed',1254),max_iterations=240)
  else:
   probs=np.eye(n)[np.asarray([p['fixed_actions'][str(j)] for j in range(a)])];meta=dict(seconds=0.,iterations=0,all_observations_per_pass=sum(map(len,p['crib'])))
  np.save(str(output)+'.marginals.npy',probs);write(str(output)+'.soft.json',meta);key,rounded=round_tables(p,probs,output)
  if key:
   out=dict(status='SAT',reason='EXACT_LEGAL_NINE_BODY_REPLAY',keys=[key],seconds=time.monotonic()-float(os.environ.get('TC1245_CASE_STARTED_MONO',start)),complete=False,rounding=rounded,soft=meta);write(output,out);return out
  if not unknown:
   out=dict(status='UNSAT',reason='SUPPLIED_COMPLETE_KEY_REPLAY_MISMATCH',keys=[],seconds=time.monotonic()-start,complete=True,rounding=rounded,soft=meta);write(output,out);return out
 out=exact(p,output,probs,rounded);out.update(rounding=rounded,soft=meta);write(output,out);return out
if __name__=='__main__':
 p=read(sys.argv[2])
 if sys.argv[1]=='superset':
  probs=np.load(p['diagnostic_marginals']);rounded=dict(best_T=read(p['diagnostic_rounding'])['best_T'])
  out=exact(p,sys.argv[3],probs,rounded);write(sys.argv[3],out)
 else:out=solve(p,sys.argv[3])
 print(out['status'],round(out['seconds'],3),flush=True)
