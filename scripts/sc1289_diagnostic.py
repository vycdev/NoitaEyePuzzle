"""Controlled exact-search toggles and bounded partial-key enumeration."""
from sc1289_solver import *
class Diagnostic(Instrumented):
 def setup(self):
  ok=super().setup()
  if ok and self.p.get('toggle') in ('bidirectional','eager_products'):
   # The original unit clauses remain. Expose their hard values as literal
   # constant vectors so inverse products can simplify their named endpoints.
   for g,v in self.p.get('fixed_names',{}).items():self.w.q[int(g)]=self.w.constant(v)
   write(str(self.output)+'.name_constants.json',dict(hard_name_constants=len(self.p.get('fixed_names',{})),extra_assumptions=0,original_unit_clauses_retained=True))
  if ok and self.p.get('toggle')=='eager_products':
   original=self.w.product;w=self.w
   def eager_product(b,t):
    start=len(w.gates);original(b,t)
    if t>=20:return
    for gate in w.gates[start:]:
     assert gate['letter'][0]=='c','WHOLE_TEXT_REQUIRED'
     for site in range(w.n):
      if site%8==0:w.checktime()
      w.expand(gate,gate['letter'][1],site)
   w.product=eager_product
  return ok
 def snapshot_assumptions(self,T,q,depth,Q=None,P=None):
  super().snapshot_assumptions(T,q,depth,Q,P)
  w=self.w;kind=self.p.get('toggle','baseline')
  if kind in ('no_snapshot','bidirectional','eager_products'):self.active=[]
  if kind=='witness_rows':
   # Any legal completion on rows not traversed by these emissions produces
   # the identical prefix. Retain only witnessed edges, never a whole move.
   self.active=[z for z in self.active if z['kind']=='name'];qs=queries([r[:depth] for r in self.p['crib']],T)
   for j in sorted(set(range(w.a))-set(w.literal_T)):
    if not qs[j]:continue
    sel=w.ids.id()
    for r in sorted(qs[j]):w.clause(-sel,w.action[j][r][T[j][r]])
    cf=0. if P is None else float(np.log(np.maximum(P[j,list(qs[j]),[T[j][r] for r in qs[j]]],1e-250)).mean())
    self.active.append(dict(lit=sel,kind='witness_move',letter=j,rows=sorted(qs[j]),confidence=cf))
  self.layers[-1]['active_assumptions_after']=len(self.active)

def diagnostic(p,output):
 toggle=p.get('toggle','baseline');old=h.LAYERS
 h.Horizon=Diagnostic
 if toggle=='fine_layers':h.LAYERS=(1,2,4,8,12,14,16,18,20,24,28,32,48,72,104,136)
 if toggle in ('bidirectional','eager_products'):p=dict(p,bidirectional_words=True)
 if toggle=='witness_rows':
  fixed={str(j):row for j,row in p.get('fixed_actions',{}).items()};used={x for rr in p['crib'] for x in rr[:-1]};n=p.get('n',83)
  unused=sorted(set(range(p.get('a',27)))-used-{int(j) for j in fixed})
  for j in unused:fixed[str(j)]=list(range(n))
  p=dict(p,fixed_actions=fixed,normalized_unread_letters=unused)
  write(str(output)+'.equivalence.json',dict(normalized_letters=unused,rows=len(unused)*n,proof='A reset message emits before updating. Only letters before its final position can affect a later emission. These actions never occur in any emitted-card dependency; replacing them by legal identity preserves every ciphertext under every card naming.',scope='Exact whole-message equivalence, independent of planted answers.'))
 if p.get('saved_soft'):
  P=np.load(p['saved_soft']+'.soft_marginals.npy');Q=np.load(p['saved_soft']+'.soft_names.npy')
  ob=Diagnostic(p,output);key=None
  try:
   ob.advance(min(30,p['cap']*.08));ob.phases(P,Q);ob.advance(ob.w.search_cap,P,Q)
   if ob.done and ob.status=='SAT':key=ob.latest
   if not key and ob.latest:
    # Full-body physical replay alone certifies an early exact-prefix key.
    key=h.replay(p,ob.latest['T'],ob.latest['q'])
   out=dict(status='SAT' if key else ob.status,reason=ob.reason,keys=[key] if key else [],seconds=ob.w.elapsed(),layers=dict(completed_depth=ob.completed,attempted_depth=ob.layers[-1]['depth'] if ob.layers else 0,retractions=len(ob.released)),progress=ob.w.progress_data)
  finally:ob.close();h.LAYERS=old
  write(output,out);return out
 anchored();out=h.solve(p,output);h.LAYERS=old;return out

def enumerate20(p,output):
 # No planted move or retained answer enters this child. Block complete legal
 # keys, then compare only their independently traced prefix witness rows.
 if not p.get('enum_anchor'):
  for tag in ('slice_FI83','fine_layers_FI83','witness_rows_FI83','bidirectional_FI83'):
   lp=G/'outputs'/(tag+'.json.layers.json')
   if lp.exists():
    matches=[z['model'] for z in read(lp)['layers'] if z.get('complete') and z['depth']==20]
    if matches:p=dict(p,enum_anchor=matches[0]);break
 p=dict(p,toggle='no_snapshot');h.LAYERS=(1,2,4,8,12,20);ob=Diagnostic(p,output);w=ob.w;rows=[];groups={};full_groups={};first_T=None;whole_unused={x for x in range(p.get('a',27)) if not any(x in rr[:-1] for rr in p['crib'])};complete=False
 try:
  if p.get('enum_anchor'):
   anchor=p['enum_anchor'];ob.setup();texts=[r[:20] for r in p['crib']]
   assert h.model.physical(texts,anchor['T'],anchor['q'],w.n,w.a)==[r[:20] for r in p['ciphertext']]
   qs=queries(texts,anchor['T'])
   for j,rr in qs.items():
    for r in rr:w.clause(w.action[j][r][anchor['T'][j][r]])
   for y in {v for rr in p['ciphertext'] for v in rr[:20]}:w.clause(w.q[y][anchor['q'][y]])
   ob.completed=20
  else:ob.advance(w.search_cap)
  while ob.completed>=20 and len(rows)<1000:
   w.checktime();w.s.conf_budget(1000);ok=w.s.solve_limited();w.rounds+=1
   if ok is None:continue
   if not ok:complete=True;break
   sm={v for v in w.s.get_model() if v>0};T,q,_=w.candidate(sm)
   if w.gate_refine(sm,T):continue
   texts=[r[:20] for r in p['crib']];assert h.model.physical(texts,T,q,w.n,w.a)==[r[:20] for r in p['ciphertext']]
   qs=queries(texts,T);sig=(tuple(q[y] for y in sorted({x for rr in p['ciphertext'] for x in rr[:20]})),tuple((j,r,T[j][r]) for j in sorted(qs) for r in sorted(qs[j])))
   gid=groups.setdefault(sig,len(groups));fullsig=tuple(map(tuple,h.model.physical(p['crib'],T,q,w.n,w.a)));fgid=full_groups.setdefault(fullsig,len(full_groups))
   if first_T is None:first_T=T
   different={j for j in range(w.a) if T[j]!=first_T[j]}
   rows.append(dict(group=gid,full_predicted_output_group=fgid,different_letters_from_first=sorted(different),only_whole_unread_letter_differences=bool(different) and different<=whole_unused,unread_rows=sum(w.n-len(qs[j]) for j in range(w.a) if j not in w.literal_T)))
   w.clause(*set([-w.action[j][r][v] for j,rr in enumerate(T) for r,v in enumerate(rr)]+[-w.q[y][v] for y,v in enumerate(q)]))
 except Cap as e:reason=str(e)
 else:reason='ENUM_DONE'
 finally:ob.close()
 out=dict(status='ENUMERATED' if rows else 'CAPPED',reason=reason,keys=[],seconds=w.elapsed(),partial_keys=len(rows),witness_equivalence_groups=len(groups),duplicates_on_unread_rows=len(rows)-len(groups),full_predicted_output_groups=len(full_groups),full_output_duplicates=len(rows)-len(full_groups),only_whole_unread_letter_differences=sum(z['only_whole_unread_letter_differences'] for z in rows),complete=complete,rows=rows,scope='All partial keys replay prefix20. Full predicted-output groups certify pairwise equivalence of their full encryptions; those predictions need not match the remaining planted ciphertext. Whole-unread-letter differences give an input-independent equivalence proof.',layers=dict(completed_depth=ob.completed,attempted_depth=ob.layers[-1]['depth'] if ob.layers else (20 if p.get('enum_anchor') else 0)),conditioned_on_solved_witness=bool(p.get('enum_anchor')))
 write(output,out);return out
if __name__=='__main__':
 mode,ip,op=sys.argv[1:];p=read(ip)
 out=enumerate20(p,op) if mode=='enumerate20' else diagnostic(p,op);print(out['status'],flush=True)
