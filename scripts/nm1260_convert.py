"""Legal-move rounding and moved-row-guided exact practice-puzzle completion."""
from nm1260_puzzle import *
from nm1260_inherited import relax
import numpy as np,heapq
from threading import Timer
from tc1245_sat import MatrixWords,Cap
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128

def local_legal(row,j,rs):
 return (j!=0 or row==list(range(len(row)))) and all((row[r]+1)%len(row)!=rs[j] for r in rs)

def candidates(prob,j,rs,limit=RANK,exhaustive=False):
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

def replay(p,T,q=None):
 if q is None:q=p.get('fixed_q')
 if q is None or any(v is None for rr in p['crib'] for v in rr):return None
 key=dict(T=T,q=q,plaintext=p['crib'])
 try:model.verify(p,key)
 except (AssertionError,ValueError,TypeError):return None
 return key

def round_tables(p,probs,output):
 n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));unknown=sorted(set(range(a))-set(fixed));choices={};meta=[]
 for j in unknown:choices[j],m=candidates(probs[j],j,rs);meta.append(m)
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

def exact(p,output,probs,rounded,names=None):
 w=MatrixWords(p,output);active=[];released=[];status='CAPPED';reason='TIME_LIMIT';initial=[];timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
 try:
  if not w.setup():status='UNSAT';reason='EXACT_INITIAL_CONTRADICTION';w.complete=True
  else:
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

   if names is not None and 'fixed_q' not in p:
    from scipy.optimize import linear_sum_assignment
    qi=linear_sum_assignment(-np.log(np.maximum(names,1e-250)))[1]
    for glyph,v in enumerate(qi):
     rank=np.sort(names[glyph]);lit=w.q[glyph][int(v)]
     if abs(lit)!=w.true:active.append(dict(letter=-1,row=glyph,value=int(v),lit=lit,confidence=float(names[glyph,v]),margin=float(rank[-1]-rank[-2]),kind='name'))
   initial=[{k:v for k,v in z.items() if k!='lit'} for z in active]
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
