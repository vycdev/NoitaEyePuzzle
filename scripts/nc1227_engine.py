"""Exact target-cell puzzle tie deletion: sound conflict bounds and legal witnesses.

Every distinct actual target cell costs one, even across overlapping windows.
The finite CP model is the common-naming, independent-window law, not a
source-position transport and not a readable-text decoder.
"""
from nc1227_common import *
from ortools.sat.python import cp_model
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2
GROUPS={'C83':[83],'D83':[83],'C41_42':[41,42],'C27_28_28':[27,28,28],'IDENTITY':[1]*83,'MULTIPLY':[1,82],'TWO_CYCLE':None}
FAMILIES=[('ISO_SHIFT','C83'),('ISO_SQUARE','C83'),('ISO_TRIANGLE','C83'),('ISO_REFLECT','D83'),('ISO_CYCLE41_42','C41_42'),('ISO_CYCLE27_28_28','C27_28_28'),('CARRY_BUTTERFLY','IDENTITY'),('CARRY_SWAP','IDENTITY'),('COPYSPAN2_SHIFT','C83'),('COPYSPAN2_MULTIPLY','MULTIPLY'),('COPYSPAN2_CYCLE','TWO_CYCLE'),('LITERAL_COPY','IDENTITY')]
def observations(ct):
 return [[(ct[w['i']][w['start']+t],ct[w['j']][w['other_start']+t],(w['j'],w['other_start']+t))for t in range(w['length'])]for w in W]
def perm(lens,q):
 a=[];off=0
 for n in lens:a.extend(off+(z+q)%n for z in range(n));off+=n
 return a
def witness(obs,key,V):
 names=key['names'];lens=key['lens'];qs=key['q'];sign=key.get('sign',[1]*len(obs));V={tuple(c)for c in V};inv={g:j for j,g in enumerate(names)}
 for w,row in enumerate(obs):
  pp=perm(lens,qs[w])if sign[w]==1 else[(qs[w]-z)%len(names)for z in range(len(names))]
  for g,h,c in row:
   if c not in V and pp[inv[g]]!=inv[h]:return False
 return True
def cores(obs,kind,alphabet=83,lens_override=None):
 out=set();reason=collections.Counter()
 def add(cs,why):
  c=tuple(sorted(set(cs)))
  if c:out.add(c);reason[why]+=1
 if kind=='IDENTITY':
  for row in obs:
   for g,h,c in row:
    if g!=h:add([c],'IDENTITY')
  return out,dict(reason)
 maps=[]
 for row in obs:
  m=collections.defaultdict(list)
  for g,h,c in row:m[g].append((h,c))
  maps.append(m)
  for a,b in itertools.combinations(row,2):
   g,h,c=a;i,j,d=b
   if (g==i and h!=j)or(h==j and g!=i):add([c,d],'PARTIAL_BIJECTION')
  if kind in ('C83','D83'):
   fixed=[c for g,h,c in row if g==h]
   moved=[(g,h,c)for g,h,c in row if g!=h]
   if kind=='C83':
    for c in fixed:
     for g,h,d in moved:add([c,d],'C83_FIXED_MOVED')
   else:
    for g,h,c in row:
     for z,d in m[h]:
      if z!=g:
       for f in fixed:add([c,d,f],'D83_FIXED_NONINVOLUTION')
  # A supported closed cycle must divide one of the public orbit lengths.
  # Odd-prime dihedral members include reflections, whose supported cycles
  # have length2. They must not inherit the rotation-only cycle restriction.
  lens=([alphabet,2]if kind=='D83'else lens_override or GROUPS[kind])
  if lens:
   simple={g:v[0]for g,v in m.items()if len({h for h,c in v})==1}
   for start in simple:
    seen={};path=[];g=start
    while g in simple and g not in seen:
     seen[g]=len(path);h,c=simple[g];path.append(c);g=h
    if g in seen:
     cycle=path[seen[g]:];n=len(cycle)
     if not any(z%n==0 for z in lens):add(cycle,'ORBIT_CYCLE')
 if kind!='D83':
  for i,a in enumerate(maps):
   for b in maps[:i]:
    for g in a.keys()&b.keys():
     for h,c in a[g]:
      for j,d in b[g]:
       for z,e in b[h]:
        for zz,f in a[j]:
         if z!=zz:add([c,d,e,f],'CYCLIC_COMMUTATOR')
 # Remove supersets: exact same lower-bound feasible set, much smaller model.
 ordered=sorted(out,key=lambda c:(len(c),c));minimal=[]
 for c in ordered:
  sc=set(c)
  if not any(set(d)<=sc for d in minimal if len(d)<=len(c)):minimal.append(c)
 return set(minimal),dict(reason)
def hitting(cs,pool):
 pool=sorted(set(pool));ids={c:i+1 for i,c in enumerate(pool)};f=WCNF()
 for c in cs:
  clause=[ids[x]for x in c if x in ids]
  if not clause:return None,None
  f.append(clause)
 for c,v in ids.items():f.append([-v],weight=1)
 with RC2(f,solver='g3')as r:
  m=r.compute()
  if m is None:return None,None
  return r.cost,[c for c,v in ids.items()if v in m]
def cpmodel(obs,kind,pool,cs=(),capcost=None,fixedV=None,alphabet=83,lens_override=None):
 n=alphabet;m=cp_model.CpModel();active={g for row in obs for g,h,c in row}|{h for row in obs for g,h,c in row};x=[m.new_int_var(0,n-1,f'x{g}')if g in active else None for g in range(n)];m.add_all_different([z for z in x if z is not None])
 if kind in ('C83','D83')and active:m.add(x[min(active)]==0)
 cells=sorted({c for row in obs for g,h,c in row});allowed=set(pool);v={c:m.new_bool_var('v_%d_%d'%c)for c in cells}
 for c in cells:
  if c not in allowed:m.add(v[c]==0)
  if fixedV is not None:m.add(v[c]==int(c in fixedV))
 for core in cs:m.add_bool_or([v[c]for c in core])
 if capcost is not None:m.add(sum(v.values())<=capcost)
 if kind=='IDENTITY':
  for row in obs:
   for g,h,c in row:
    if g!=h:m.add(v[c]==1)
  return m,x,[],v,None
 lens=lens_override if lens_override else GROUPS[kind];split=None
 if kind=='TWO_CYCLE':split=m.new_int_var(1,n//2,'split');lens=None
 params=[]
 for w,row in enumerate(obs):
  if kind=='D83':
   flip=m.new_bool_var(f'flip{w}');q=m.new_int_var(0,n-1,f'q{w}');params.append([flip,q])
   for e,(g,h,c)in enumerate(row):
    z=m.new_int_var(-2,2,f'z{w}_{e}');m.add(x[h]-x[g]-q==n*z).only_enforce_if([~v[c],~flip]);m.add(x[h]+x[g]-q==n*z).only_enforce_if([~v[c],flip])
  else:
   mods=[split,n-split]if kind=='TWO_CYCLE'else lens
   offsets=[0,split]if kind=='TWO_CYCLE'else list(itertools.accumulate([0]+lens))[:-1]
   qvars={};qrow=[]
   for k,mod in enumerate(mods):
    key=k if kind=='TWO_CYCLE'else mod
    if key not in qvars:
     q=m.new_int_var(0,n-1,f'q{w}_{k}');m.add(q<mod);qvars[key]=q
    qrow.append(qvars[key])
   params.append(qrow)
   for e,(g,h,c)in enumerate(row):
    flag=[]
    for k,(off,mod,q)in enumerate(zip(offsets,mods,qrow)):
     f=m.new_bool_var(f'orb{w}_{e}_{k}');flag.append(f)
     m.add(x[g]>=off).only_enforce_if(f);m.add(x[g]<off+mod).only_enforce_if(f)
     m.add(x[h]>=off).only_enforce_if([f,~v[c]]);m.add(x[h]<off+mod).only_enforce_if([f,~v[c]])
     wrap=m.new_bool_var(f'wrap{w}_{e}_{k}')
     m.add(x[h]==x[g]+q).only_enforce_if([f,~wrap,~v[c]]);m.add(x[h]==x[g]+q-mod).only_enforce_if([f,wrap,~v[c]])
    m.add_exactly_one(flag)
 return m,x,params,v,split
def extract(s,x,params,split,kind,alphabet=83,lens_override=None):
 inv=[s.value(z)if z is not None else None for z in x];free=iter(sorted(set(range(alphabet))-set(inv)));inv=[next(free)if z is None else z for z in inv];names=[inv.index(i)for i in range(alphabet)];lens=lens_override or GROUPS[kind]
 if split is not None:lens=[s.value(split),alphabet-s.value(split)]
 q=[];sign=[]
 for row in params:
  vals=[s.value(z)for z in row]
  if kind=='D83':sign.append(-1 if vals[0]else 1);q.append(vals[1])
  else:
   # CRT by direct small order scan, correct for repeated orbit lengths too.
   q.append(next(z for z in range(math.lcm(*lens))if all(z%a==v for a,v in zip(lens,vals))))
 return dict(names=names,lens=lens,q=q,sign=sign if sign else[1]*len(params))
def solve(obs,kind,pool,cap=2,known=None,tag=None):
 tick=time.monotonic();cs,why=cores(obs,kind);lb,hv=hitting(cs,pool);rec=dict(kind=kind,lower=lb,upper=None,k_min=None,status='UNKNOWN',core_count=len(cs),core_reasons=why,count_cap=1,optimal_V_count_capped=None)
 if lb is None:return rec|dict(status='INFEASIBLE_POOL',seconds=time.monotonic()-tick)
 V0=None
 if known and set(map(tuple,known['V']))<=set(pool)and witness(obs,known['key'],known['V']):V0=sorted(map(tuple,known['V']));rec['upper']=len(V0)
 if kind=='IDENTITY':
  V0=sorted({c for row in obs for g,h,c in row if g!=h});assert len(V0)==lb
  key=dict(names=list(range(83)),lens=[1]*83,q=[0]*len(obs));rec.update(upper=lb,key=key)
 elif V0 is not None:rec['key']=known['key']
 if rec['upper']==lb:
  return rec|dict(status='OPTIMAL',k_min=lb,V=[list(c)for c in V0],optimal_V_count_capped=1,proof='Sound conflict-core MaxSAT lower bound equals independently verified complete legal transport witness upper bound.',cores=[[list(c)for c in a]for a in sorted(cs)],seconds=time.monotonic()-tick)
 # Refine the hitting-set optimum with the pinned complete finite oracle.
 from nc1227_finite import decide
 refinements=0
 while time.monotonic()-tick<cap*.7 and refinements<1000:
  legal,key,method=decide(obs,kind,hv,cap=min(.15,max(.01,cap*.7-(time.monotonic()-tick))))
  if legal:
   assert witness(obs,key,hv)
   return rec|dict(status='OPTIMAL',k_min=lb,upper=lb,V=[list(c)for c in hv],key=key,optimal_V_count_capped=1,proof='Exact conflict MaxSAT lower bound and finite forest/CRT/orbit-packing legal witness.',finite_refinements=refinements,cores=[[list(c)for c in a]for a in sorted(cs)],seconds=time.monotonic()-tick)
  if legal is None:break
  # If all these retained target equations are contradictory, any legal
  # deletion must remove at least one of their actual target cells.
  core=tuple(sorted({c for row in obs for g,h,c in row if c not in set(hv)}));cs.add(core);refinements+=1
  lb,hv=hitting(cs,pool)
  if lb is None:return rec|dict(status='INFEASIBLE_POOL',lower=None,seconds=time.monotonic()-tick)
  rec['lower']=lb
  if V0 is not None and lb==len(V0):
   return rec|dict(status='OPTIMAL',k_min=lb,upper=lb,V=[list(c)for c in V0],optimal_V_count_capped=1,proof='Exact refined MaxSAT lower bound equals known legal witness.',finite_refinements=refinements,cores=[[list(c)for c in a]for a in sorted(cs)],seconds=time.monotonic()-tick)
 m,x,params,v,split=cpmodel(obs,kind,pool,cs,rec['upper']);m.minimize(sum(v.values()))
 if known:
  inv={g:i for i,g in enumerate(known['key']['names'])}
  for g,z in enumerate(x):
   if z is not None:m.add_hint(z,inv[g])
  for c,z in v.items():m.add_hint(z,int(c in set(map(tuple,known['V']))))
 error=m.validate();assert not error,error
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,cap-(time.monotonic()-tick));s.parameters.random_seed=1227;s.parameters.cp_model_presolve=True
 st=s.solve(m);rec['cp_status']=s.status_name(st);rec['lower']=max(lb,math.ceil(s.best_objective_bound-1e-7))if st!=cp_model.INFEASIBLE else lb
 if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  vv=sorted(c for c,z in v.items()if s.value(z));key=extract(s,x,params,split,kind);assert witness(obs,key,vv)
  rec.update(upper=len(vv),V=[list(c)for c in vv],key=key)
 elif V0 is not None:rec['V']=[list(c)for c in V0]
 if st==cp_model.INFEASIBLE:rec.update(status='INFEASIBLE_POOL',upper=None)
 elif rec['upper'] is not None and rec['lower']==rec['upper']:rec.update(status='OPTIMAL',k_min=rec['upper'],optimal_V_count_capped=1,proof='Finite single-thread CP-SAT optimum, with scalar transport witness replay; core bounds retained.')
 rec.update(seconds=time.monotonic()-tick)
 if tag:
  path=G/f'inputs/{tag}.pbtxt';m.export_to_file(str(path));rec['model']=pin(path)
 rec['cores']=[[list(c)for c in a]for a in sorted(cs)];return rec
