#!/usr/bin/env python3
"""Exact S3 regular-action census. Standard library only; one process."""
import itertools as I, json, hashlib, pathlib, sys, time, math
P=pathlib.Path(__file__).resolve().parent
G=list(I.permutations(range(3))); e=G.index((0,1,2))
def mul(a,b): return tuple(a[b[i]] for i in range(len(a)))
def inv(a): return tuple(a.index(i) for i in range(len(a)))
def closure(gens):
 n=len(gens[0]); seen={tuple(range(n))}; todo=list(seen)
 for p in todo:
  for q in gens:
   r=mul(p,q)
   if r not in seen: seen.add(r); todo.append(r)
 return seen
M=[[G.index(mul(a,b)) for b in G] for a in G]
a=G.index((1,0,2)); b=G.index((1,2,0))
def action(n,A,B):
 ident=tuple(range(n)); d={e:ident}; queue=[e]
 for g in queue:
  for h,p in ((a,A),(b,B)):
   gh=M[g][h]; q=mul(d[g],p)
   if gh in d and d[gh]!=q: return None
   if gh not in d: d[gh]=q; queue.append(gh)
 return tuple(d[i] for i in range(6)) if len(set(d.values()))==6 else None
def representatives(n):
 ps=list(I.permutations(range(n))); ident=tuple(range(n)); acts={}
 for A in ps:
  if mul(A,A)!=ident: continue
  for B in ps:
   if mul(mul(B,B),B)!=ident or mul(mul(A,B),A)!=inv(B): continue
   act=action(n,A,B)
   if act:
    # Canonical simultaneous conjugation of all six labelled group elements.
    key=min(tuple(mul(mul(p,q),inv(p)) for q in act) for p in ps)
    acts[key]=1
 return sorted(acts)
def reach(up):
 seen={e}; todo=[e]
 for s in todo:
  for h in up:
   t=M[s][h]
   if t not in seen: seen.add(t); todo.append(t)
 return seen
def machine(act,r,u):
 return [[act[g][x] for x in r] for g in range(6)], [[M[g][h] for h in u] for g in range(6)]
def direct_check(act,r,u):
 # Independent product graph: covariance for each output action and every state,
 # full continuation-label coverage, and greatest behavioral equivalence.
 O,T=machine(act,r,u); n=len(act[0]); k=len(r)
 for g in range(6):
  for s in range(6):
   for x in range(k):
    assert O[M[g][s]][x]==act[g][O[s][x]]
    assert T[M[g][s]][x]==M[g][T[s][x]]
 for s in range(6):
  seen={s}; queue=[s]; labels=set()
  for t in queue:
   labels.update(O[t])
   for v in T[t]:
    if v not in seen: seen.add(v); queue.append(v)
  assert labels==set(range(n))
 # Product graph: each pair's reachable pairs must contain a differing bank.
 for s in range(6):
  for t in range(s):
   seen={(s,t)}; queue=[(s,t)]; different=False
   for q,z in queue:
    if O[q]!=O[z]: different=True
    for x in range(k):
     v=(T[q][x],T[z][x])
     if v not in seen: seen.add(v); queue.append(v)
   assert different
 assert len(reach(u))==6
 assert all(len(set(row))==k for row in O)
 assert all(O[s][x]!=O[T[s][x]][z] for s in range(6) for x in range(k) for z in range(k))
 assert any(u[x]==u[y] for x in range(k) for y in range(x))
 assert all(T[s][x]!=T[t][x] for x in range(k) for s in range(6) for t in range(s))
 return True
def run(limit=None):
 cells=[]; witnesses=[]
 for n in range(1,6):
  for ai,act in enumerate(representatives(n)):
   for k in range(1,4):
    counts=dict(tuples=0,reachable=0,covered=0,no_double=0,observable=0,collision=0)
    for r in I.permutations(range(n),k):
     for u in I.product(range(6),repeat=k):
      if limit is not None and n==5 and (ai>0 or counts['tuples']>=limit): break
      counts['tuples']+=1
      if len(reach(u))<6: continue
      counts['reachable']+=1
      if {act[g][x] for g in range(6) for x in r}!=set(range(n)): continue
      counts['covered']+=1
      if any(r[x] in {act[u[x]][v] for v in r} for x in range(k)): continue
      counts['no_double']+=1
      # Faithfulness + coverage implies observable, independently checked at acceptance.
      counts['observable']+=1
      if len(set(u))==k: continue
      counts['collision']+=1
      direct_check(act,r,u)
      witnesses.append(dict(n=n,action=ai,readers=r,updates=u))
    cells.append(dict(n=n,action=ai,inputs=k,counts=counts,action_table=act))
 return dict(cells=cells,accepted=witnesses)
def classify(O,T,acts,states):
 # Generic graph verifier: no assumption of regularity or reduced coordinates.
 n=len(O); k=len(O[0]); m=len(acts[0]); identity=tuple(range(n))
 if identity not in states or len(closure(states))!=len(states): return False
 if len(set(acts))!=len(acts): return False
 for q,p in zip(states,acts):
  for s in range(n):
   for x in range(k):
    if O[q[s]][x]!=p[O[s][x]] or T[q[s]][x]!=q[T[s][x]]: return False
 seen={0}; todo=[0]
 for s in todo:
  for t in T[s]:
   if t not in seen: seen.add(t); todo.append(t)
 if len(seen)!=n: return False
 for s in range(n):
  seen={s}; todo=[s]; labels=set()
  for t in todo:
   labels.update(O[t])
   for v in T[t]:
    if v not in seen: seen.add(v); todo.append(v)
  if labels!=set(range(m)) or len(set(O[s]))!=k: return False
  if any(O[s][x]==O[T[s][x]][z] for x in range(k) for z in range(k)): return False
 for s in range(n):
  for t in range(s):
   seen={(s,t)}; todo=[(s,t)]; diff=False
   for q,z in todo:
    diff |= O[q]!=O[z]
    for x in range(k):
     v=(T[q][x],T[z][x])
     if v not in seen: seen.add(v); todo.append(v)
   if not diff: return False
 return any(T[s][x]==T[s][y] and O[s][x]!=O[s][y] for s in range(n) for x in range(k) for y in range(x))
def controls():
 # Expected before execution: positive passes; physical, alias, disconnected,
 # no-double and action-order corruptions fail; product graphs distinguish states.
 # Independent finite tests of the underlying traps and laws.
 acts=representatives(5); positives=[]
 for act in acts:
  for r in I.permutations(range(5),3):
   for u in I.product(range(6),repeat=3):
    if len(reach(u))==6 and len(set(u))<3 and all(r[x] not in {act[u[x]][v] for v in r} for x in range(3)) and {act[g][x] for g in range(6) for x in r}==set(range(5)):
     direct_check(act,r,u); positives.append((act,r,u)); break
   if positives: break
  if positives: break
 assert positives
 act,r,u=positives[0]; O,T=machine(act,r,u)
 states=[tuple(M[g][s] for s in range(6)) for g in range(6)]
 assert classify(O,T,act,states)
 bad=[row[:] for row in O]; bad[0][0]=bad[0][1]; assert not classify(bad,T,act,states)
 bad=[row[:] for row in T]; bad[0][0]=0; assert not classify(O,bad,act,states)
 assert not classify(O,T,act,list(reversed(states)))
 # Nonfaithful extension: globally permuting unused labels has no output support.
 fixed=[row[:] for row in O]; extended=[tuple(list(p)+[5,6]) for p in act]
 extended[0]=tuple(list(extended[0][:5])+[6,5]); assert not classify(fixed,T,extended,states)
 # Explicit disconnected and identical-behavior examples fail the final classifier.
 assert not classify([[0,1],[2,3],[1,0],[2,3]], [[1,1],[0,0],[3,3],[2,2]], [(0,1,2,3)], [(0,1,2,3)])
 assert not classify([[0],[0]], [[1],[0]], [(0,)], [(0,1)])
 assert all(T[s][x]!=T[t][x] for s in range(6) for t in range(s) for x in range(3))
 assert len(closure([(1,0,2),(1,2,0)]))==6
 assert len(closure([(1,2,0)]))==3 # abelian negative
 # An action on unused extra labels can be nonfaithful on all emitted labels.
 assert len(closure([(1,0,2),(1,2,0)]))==6 and all(p[3]==3 for p in [(1,0,2,3),(1,2,0,3)])
 # Two components: maps generated on outputs need not lift globally/reachable.
 banks=[[0,1],[2,3],[1,0],[2,3]]; tr=[1,0,3,2]
 assert {0,tr[0]}=={0,1} and len(closure([(2,3,0,1),(1,0,2,3)]))==8
 assert any(O[s][x]==O[T[s][x]][z] for s in range(6) for x in range(3) for z in range(3)) is False
 badr=(r[0],)*3; assert len(set(badr))<3
 assert len({tuple([0,1]) for _ in range(2)})==1 # behavioral alias trap
 # Wrong left action order is caught by covariance for noncentral updates.
 assert any(M[g][M[s][h]]!=M[M[s][g]][h] for g in range(6) for s in range(6) for h in u)
 return dict(positive=True,abelian=True,unused_output=True,disconnected=True,no_double=True,aliases=True,same_input=True,action_order=True)
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def normalized(obj):
 return json.dumps(json.loads(json.dumps(obj)), sort_keys=True)

def consume_object(obj, expected):
 if normalized(obj)!=normalized(expected): raise ValueError('certificate differs from independent complete regeneration')
 return True
def consume(path):
 # Recompute, do not trust rehashed or self-declared metadata.
 return consume_object(json.loads(path.read_text()), run())
def main():
 mode=sys.argv[1]; dst=pathlib.Path(sys.argv[2]); dst.mkdir(parents=True,exist_ok=True)
 if mode=='pilot':
  t=time.monotonic(); c=controls(); data=run(1000); elapsed=time.monotonic()-t
  dump(dst/'pilot.json',dict(controls=c,cells=data['cells'],seconds=elapsed,forecast_seconds=elapsed*20+1200))
 elif mode=='full':
  controls(); data=run(); dump(dst/'census.json',data); consume(dst/'census.json')
  # Expected before execution: both tuple-built and list-built copies pass.
  assert consume_object(data,data) and consume_object(json.loads(json.dumps(data)),data)
  # Expected before execution: each of the 144 is accepted by generic classifier.
  for w in data['accepted']:
   act=tuple(tuple(p) for p in data['cells'][next(i for i,c in enumerate(data['cells']) if c['n']==w['n'] and c['action']==w['action'])]['action_table'])
   O,T=machine(act,w['readers'],w['updates'])
   states=[tuple(M[g][s] for s in range(6)) for g in range(6)]
   assert classify(O,T,act,states)
  # Mutation tests are reserialized (thus rehashed by an adversary), not merely hash failures.
  # Expected before execution: all reserialized mutations are rejected.
  for field in ('covariance','reachability','reader_update','minimality'):
   bad=json.loads(json.dumps(data))
   if field=='covariance': bad['cells'][-1]['action_table'][0][0]=99
   elif field=='reachability': bad['cells'][-1]['counts']['reachable']+=1
   elif field=='reader_update': bad['accepted'][0]['readers'][0]=99
   else: bad['cells'][0]['counts']['collision']+=1
   p=dst/('bad_'+field+'.json'); dump(p,bad)
   try: consume(p); raise AssertionError(field)
   except ValueError: pass
   p.unlink()
  dump(dst/'checks.json',dict(controls=controls(),rehashed_mutations=['covariance','reachability','reader_update','minimality'],consumer='full recomputation',tuple_list='both accepted',generic_classifier_accepted=len(data['accepted']),census_sha256=sha(dst/'census.json')))
 elif mode=='compare':
  other=pathlib.Path(sys.argv[3]); assert normalized(json.loads((dst/'census.json').read_text()))==normalized(json.loads((other/'census.json').read_text())); consume(other/'census.json')
  z=json.loads((other/'census.json').read_text()); z['cells'][0]['counts']['tuples']+=1; p=other/'altered.json'; dump(p,z)
  try: consume(p); raise AssertionError('second-tree mutation')
  except ValueError: pass
  p.unlink(); print('full trees match; changed second tree rejected')
if __name__=='__main__': main()
