"""Exact, language-free existence circuit; bounded calls return UNKNOWN."""
from kb1185_model import *
from ortools.sat.python import cp_model

def solve(m,ct,cap=60,supplied=None,fixed_h=None):
 tick=time.monotonic();n=m['n'];A=m['A'];K=m['K'];bank=m['bank'];B=set(bank)
 # Independently proved full-size adjacent-range certificate.
 disjoint=all(not B&{u[x] for x in B} for u in m['actions'])
 double=next(((b,t) for b,r in enumerate(ct) for t in range(len(r)-1) if r[t]==r[t+1]),None)
 if double and disjoint:return dict(status='UNSAT',seconds=time.monotonic()-tick,certificate=dict(kind='adjacent_range',body=double[0],offset=double[1],all_pairs_checked=A*A*K),witnesses=[])
 model=cp_model.CpModel();initial=[model.NewIntVar(0,n-1,f'D{x}') for x in range(n)];model.AddAllDifferent(initial);H=[model.NewIntVar(0,K-1,f'h{a}') for a in range(A)]
 if supplied is not None:
  for x,g in enumerate(supplied):model.Add(initial[x]==g)
 if fixed_h is not None:
  for a,c in enumerate(fixed_h):model.Add(H[a]==c)
 trie=[dict(parent=-1,g=-1,depth=0,ch={})];paths=[]
 for row in ct:
  p=0;path=[]
  for g in row:
   if g not in trie[p]['ch']:
    trie[p]['ch'][g]=len(trie);trie.append(dict(parent=p,g=g,depth=trie[p]['depth']+1,ch={}))
   p=trie[p]['ch'][g];path.append(p)
  paths.append(path)
 taus=[[u[(x-1)%n] for x in range(n)] for u in m['actions']];changed=sorted({x for tau in taus for x in range(n) if tau[x]!=x});after={0:initial};letters={}
 for v in range(1,len(trie)):
  z=trie[v];t=z['depth']-1;deck=after[z['parent']];a=model.NewIntVar(0,A-1,f'a{v}');letters[v]=a;model.AddElement(a,[deck[(x+t)%n] for x in bank],z['g'])
  if not z['ch']:continue
  c=model.NewIntVar(0,K-1,f'c{v}');model.AddElement(a,H,c);cond=[model.NewBoolVar(f'u{v}_{k}') for k in range(K)];model.AddExactlyOne(cond)
  for k in range(K):model.Add(c==k).OnlyEnforceIf(cond[k])
  new=deck.copy()
  for x in changed:
   site=(x+t)%n;q=model.NewIntVar(0,n-1,f'E{v}_{site}');new[site]=q
   for k,tau in enumerate(taus):model.Add(q==deck[(tau[x]+t)%n]).OnlyEnforceIf(cond[k])
  after[v]=new
 setup=time.monotonic()-tick;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1185000000;s.parameters.max_time_in_seconds=max(.001,cap-setup);status=s.Solve(model);name=s.StatusName(status)
 if status==cp_model.MODEL_INVALID:raise RuntimeError(s.ResponseStats())
 out=dict(status='SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if status==cp_model.INFEASIBLE else 'UNKNOWN',backend=name,seconds=time.monotonic()-tick,setup_seconds=setup,branches=s.NumBranches(),conflicts=s.NumConflicts(),events=len(trie)-1,witnesses=[])
 if out['status']=='SAT':
  w=dict(h=[s.Value(h) for h in H],naming=[s.Value(d) for d in initial],plaintext=[[s.Value(letters[v]) for v in p] for p in paths]);assert scalar(m,w['plaintext'],w['naming'],w['h'])==ct;out['witnesses'].append(w);out['exact_reencryption']=True
 return out
if __name__=='__main__':
 x=read(sys.argv[1]);o=solve(x['model'],x['ciphertext'],x['seconds'],x.get('supplied'),x.get('fixed_h'));write(sys.argv[2],o)
