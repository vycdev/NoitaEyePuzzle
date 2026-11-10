"""Exact depth layers and exact reset-name completion for practice decks.

Soft arrays choose phases and a finite rounding order only. They never remove
an action or a name from the exact search. A failed finite beam proves nothing.
"""
from nh1266_convert import *
from nh1266_soft import joint_relax,bootstrap,hard
from scipy.optimize import linear_sum_assignment
LAYERS=(1,2,4,8,12,20,32,48,72,104,136)

def complete_names(p,T,Q=None,all_completions=False):
 """Exactly solve names for a fixed legal move tuple by physical reset paths.

Observed names are forced. Unused names form a free bijection, completed by
assignment in soft-score order, or exhaustively for the tiny solution audit.
 """
 n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a)
 if not model.legal(T,n,a,2):return [] if all_completions else None
 mapping={int(g):v for g,v in p.get('fixed_names',{}).items()};inverse={v:g for g,v in mapping.items()}
 if 'fixed_q' in p:mapping=dict(enumerate(p['fixed_q']));inverse={v:g for g,v in mapping.items()}
 if len(inverse)!=len(mapping):return [] if all_completions else None
 for text,ct in zip(p['crib'],p['ciphertext']):
  deck=list(range(n))
  for x,y in zip(text,ct):
   if x is None:raise ValueError('WHOLE_PRACTICE_TEXT_REQUIRED')
   v=deck[rs[x]]
   if (y in mapping and mapping[y]!=v) or (v in inverse and inverse[v]!=y):return [] if all_completions else None
   mapping[y]=v;inverse[v]=y
   deck=[deck[(u+1)%n] for u in T[x]]
 missing=[y for y in range(n) if y not in mapping];values=[v for v in range(n) if v not in inverse]
 if all_completions:completions=itertools.permutations(values)
 elif Q is not None and missing:
  ix=linear_sum_assignment(-np.log(np.maximum(Q[np.ix_(missing,values)],1e-250)))[1];completions=[[values[j] for j in ix]]
 else:completions=[values]
 keys=[]
 for rem in completions:
  qq=[mapping.get(y,-1) for y in range(n)]
  for y,v in zip(missing,rem):qq[y]=v
  key=replay(p,T,qq)
  if key:
   if not all_completions:return key
   keys.append(key)
 return keys if all_completions else None

def exact_round(p,P,Q,output):
 n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);fixed={int(j):v for j,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));unknown=sorted(set(range(a))-set(fixed));choices={};meta=[]
 for j in unknown:
  choices[j],m=candidates(P[j],j,rs);meta.append(m)
 T=[fixed[j] if j in fixed else choices[j][0]['row'] for j in range(a)];initial=tuple(0 for _ in unknown);score=lambda inds:sum(choices[j][i]['score'] for j,i in zip(unknown,inds));heap=[(-score(initial),initial)];seen={initial};checks=0;key=None
 while heap and checks<BEAM:
  _,inds=heapq.heappop(heap);TT=[r[:] for r in T]
  for j,i in zip(unknown,inds):TT[j]=choices[j][i]['row']
  checks+=1;key=complete_names(p,TT,Q)
  if key:break
  for ix,j in enumerate(unknown):
   if inds[ix]+1>=len(choices[j]):continue
   nex=list(inds);nex[ix]+=1;nex=tuple(nex)
   if nex not in seen:seen.add(nex);heapq.heappush(heap,(-score(nex),nex))
 diag=dict(best_T=T,letters=meta,top_choices={str(j):v for j,v in choices.items()},replay_checks=checks,beam_width=BEAM,top_r=RANK,stage='exact_name_completion' if key else 'layered_SAT_needed',exact_name_completion_per_candidate=True)
 write(str(output)+'.round.json',diag);return key,diag

class Horizon:
 def __init__(self,p,output):
  # No full-ciphertext fold is allowed to introduce a future observation.
  self.p=dict(p,fold_words=False,default_channels=True,sat_solver='glucose4');self.w=MatrixWords(self.p,output);self.output=Path(output);self.active=[];self.released=[];self.layers=[];self.latest=None;self.completed=0;self.started=False;self.done=False;self.status='CAPPED';self.reason='LAYER_BUDGET';self.total_retractions=0
 def setup(self):
  w=self.w;ok=w.setup();self.started=True
  if not ok:self.done=True;self.status='UNSAT';self.reason='EXACT_INITIAL_CONTRADICTION';return False
  for y,v in self.p.get('fixed_names',{}).items():w.clause(w.q[int(y)][v])
  return True
 def phases(self,P,Q):
  w=self.w;phase=[]
  for j in set(range(w.a))-set(w.literal_T):
   # Phases are neither clauses nor assumptions: all alternatives stay legal.
   for r,v in enumerate(P[j].argmax(axis=1)):phase.append(w.action[j][r][int(v)])
  for y,v in enumerate(hard(Q)):phase.append(w.q[y][v])
  w.s.set_phases([l for l in phase if abs(l)!=w.true])
 def snapshot_assumptions(self,T,q,depth,Q=None,P=None):
  w=self.w;active=[]
  for j in sorted(set(range(w.a))-set(w.literal_T)):
   sel=w.ids.id()
   for r,v in enumerate(T[j]):w.clause(-sel,w.action[j][r][v])
   cf=0. if P is None else float(np.log(np.maximum(P[j,np.arange(w.n),T[j]],1e-250)).mean())
   active.append(dict(lit=sel,kind='move',letter=j,value=T[j],confidence=cf))
  glyphs=sorted({y for rr in self.p['ciphertext'] for y in rr[:depth]})
  for y in glyphs:
   lit=w.q[y][q[y]]
   if abs(lit)!=w.true:active.append(dict(lit=lit,kind='name',glyph=y,value=q[y],confidence=0. if Q is None else float(np.log(max(Q[y,q[y]],1e-250)))))
  self.active=active
 def advance(self,until,P=None,Q=None):
  w=self.w
  if self.done:return
  if not self.started and not self.setup():return
  timer=Timer(max(.001,until-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
  try:
   for depth in [d for d in LAYERS if d>self.completed]:
    if w.elapsed()>=until:raise Cap('LAYER_SLICE_LIMIT')
    w.s.clear_interrupt();beg=w.elapsed();entry=dict(depth=depth,observations=sum(min(depth,len(rr)) for rr in self.p['ciphertext']),started_seconds=beg,complete=False,retractions_before=len(self.released));self.layers.append(entry);write(str(self.output)+'.layers.json',dict(layers=self.layers,released=self.released))
    for b,row in enumerate(self.p['ciphertext']):
     for t in range(min(depth,len(row))):
      if w.elapsed()>=until:raise Cap('LAYER_SLICE_LIMIT')
      w.product(b,t)
    while True:
     if w.elapsed()>=until:raise Cap('LAYER_SLICE_LIMIT')
     w.checktime();ok=w.s.solve_limited(assumptions=[z['lit'] for z in self.active],expect_interrupt=True);w.rounds+=1
     if ok is None:raise Cap('LAYER_SLICE_LIMIT')
     if not ok:
      if self.active:
       core=set(w.s.get_core() or [z['lit'] for z in self.active]);hits=[z for z in self.active if z['lit'] in core]
       if hits:
        worst=min(hits,key=lambda z:(z['confidence'],z['kind'],z.get('letter',z.get('glyph',-1))));self.active.remove(worst);self.released.append(dict(depth=depth,kind=worst['kind'],index=worst.get('letter',worst.get('glyph')),core_size=len(core)));continue
      self.done=True;self.status='UNSAT';self.reason='EXACT_BASE_UNSAT';entry.update(status='UNSAT',finished_seconds=w.elapsed());return
     sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
     if w.gate_refine(sm,T):continue
     # Every observation in this layer has an exact active word product.
     # Physical prefix replay independently checks the fitted model.
     prefixes=[r[:depth] for r in self.p['crib']];ct=[r[:depth] for r in self.p['ciphertext']]
     assert model.physical(prefixes,T,q,w.n,w.a)==ct,'PREFIX_PRODUCT_REPLAY_DISAGREEMENT'
     self.latest=dict(T=T,q=q,plaintext=self.p['crib']);self.completed=depth;entry.update(complete=True,finished_seconds=w.elapsed(),seconds=w.elapsed()-beg,status='SAT',retractions=len(self.released)-entry['retractions_before'],model=self.latest)
     self.snapshot_assumptions(T,q,depth,Q,P);write(str(self.output)+'.layers.json',dict(layers=self.layers,released=self.released));break
    if depth>=max(map(len,self.p['ciphertext'])):
     model.verify(self.p,self.latest);self.done=True;self.status='SAT';self.reason='EXACT_LEGAL_ALL_BODY_LAYER_REPLAY';return
  except Cap as e:self.reason=str(e)
  finally:
   timer.cancel();timer.join();w.s.clear_interrupt();w.progress('layer_checkpoint');write(str(self.output)+'.layers.json',dict(layers=self.layers,released=self.released))
 def close(self):self.w.s.delete()

def solve(p,output):
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);h=None;P=None;Q=None;meta={};rounded={};key=None
 # Opening layers get the first 30s, before global soft ordering is computed.
 try:
  h=Horizon(p,output);h.advance(min(30,p['cap']*.08))
  if h.done and h.status=='SAT':key=h.latest
  if not h.done:
   if 'fixed_q' in p:
    P,meta=relax(p,min(120,p['cap']*.4),seed=1254,max_iterations=240);Q=np.eye(n)[p['fixed_q']]
   else:P,Q,meta=joint_relax(p,min(240,p['cap']*.45),max_iterations=480)
   np.save(str(output)+'.soft_marginals.npy',P);np.save(str(output)+'.soft_names.npy',Q);write(str(output)+'.soft.json',meta)
   key,rounded=exact_round(p,P,Q,output)
   if not key:
    h.phases(P,Q);h.advance(h.w.search_cap,P,Q)
    if h.done and h.status=='SAT':key=h.latest
  selected=key or h.latest
  # Fitted exact layer candidate is the primary top-1 report; soft tables remain
  # separately retained for comparison and never masquerade as exact marginals.
  if selected:
   fitP=np.eye(n)[np.asarray(selected['T'])];fitQ=np.eye(n)[selected['q']]
  else:
   if P is None:P=np.eye(n)[np.tile(np.arange(n),(a,1))]
   if Q is None:Q=bootstrap(p)[0]
   fitP=P;fitQ=Q
  np.save(str(output)+'.marginals.npy',fitP);np.save(str(output)+'.names.npy',fitQ)
  if key:model.verify(p,key)
  out=dict(status='SAT' if key else h.status,reason='EXACT_RESET_NAME_COMPLETION' if key and rounded.get('stage')=='exact_name_completion' else h.reason,keys=[key] if key else [],complete=h.status=='UNSAT',seconds=time.monotonic()-start,rounding=rounded,soft=meta,layers=dict(completed_depth=h.completed,attempted_depth=h.layers[-1]['depth'] if h.layers else 0,retractions=len(h.released),entries=len(h.layers)),progress=h.w.progress_data,top1_scope='Returned exact key, else latest completed exact-layer model, else soft table; no claim of globally correct capped values')
 finally:
  if h is not None:h.close()
 write(output,out);return out
