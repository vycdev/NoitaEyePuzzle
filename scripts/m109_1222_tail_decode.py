"""Exact finite CP-SAT puzzle decoder; one search worker and no language fit."""
from m109_1222_tail_root import *
from ortools.sat.python import cp_model
def encode_mutant(d,k,sigma,pt,root_state=0):
 out=[]
 for b,row in enumerate(pt):
  s=root_state;h=0;rr=[]
  for t,a in enumerate(row):
   if t in boundaries(b):s=root_state
   if t==ALIGN[b]:h=digest(d['digest'],row[:t])
   rr.append(sigma[emit(d,k,b,t,s,a,h)]);s=advance(d,s,a)
  out.append(rr)
 return out
def model(d,k,ct,spec,domains=None):
 m=cp_model.CpModel();iv=lambda lo,hi,n:m.new_int_var(lo,hi,n)
 def eq(v,a):
  x=m.new_bool_var('eq');m.add(v==a).only_enforce_if(x);m.add(v!=a).only_enforce_if(x.Not());return x
 def cmp(a,b,op):
  x=m.new_bool_var('cmp');m.add(a<b if op=='lt'else a!=b).only_enforce_if(x);m.add(a>=b if op=='lt'else a==b).only_enforce_if(x.Not());return x
 xs=[iv(0,82,f'X{g}')for g in range(83)];m.add_all_different(xs)
 if domains:
  for g,zz in domains.items():m.add_allowed_assignments([xs[g]],[(z,)for z in sorted(zz)])
 if spec.get('sigma'):
  for z,g in enumerate(spec['sigma']):m.add(xs[g]==z)
 pt=[[iv(0,26,f'a{b}_{t}')for t in range(len(row))]for b,row in enumerate(ct)]
 crib=spec.get('crib',[])
 for b,row in enumerate(crib):
  for t,a in enumerate(row):
   if a>=0:m.add(pt[b][t]==a)
 for b,t,c,u,n in spec.get('copies',[]):
  for off in range(n):m.add(pt[b][t+off]==pt[c][u+off])
 for b,row in enumerate(pt):
  residues=[]
  for a in row:
   r=iv(0,2,'a_mod3');m.add_modulo_equality(r,a,3);residues.append(r)
  h=iv(0,48,'h');pre=row[:ALIGN[b]];kind=d['digest']
  if len(row)<=ALIGN[b]:m.add(h==0)
  elif kind=='DOUBLE_SUM_SQUARE':
   h1=iv(0,6,'sum7');h2=iv(0,6,'square7');m.add_modulo_equality(h1,sum(a+1 for a in pre),7);vv=[]
   for a in pre:
    z=iv(1,729,'square');m.add_element(a,[(j+1)**2 for j in range(27)],z);vv.append(z)
   m.add_modulo_equality(h2,sum(vv),7);m.add(h==h1+7*h2)
  elif kind in('SUM','WEIGHTED','ALTERNATING'):
   weights=[1 if kind=='SUM'else j+1 if kind=='WEIGHTED'else(-1)**j for j in range(len(pre))];m.add_modulo_equality(h,70000+sum(w*(a+1)for w,a in zip(weights,pre)),7)
  elif kind=='SQUARE':
   vv=[]
   for a in pre:
    z=iv(1,729,'square');m.add_element(a,[(j+1)**2 for j in range(27)],z);vv.append(z)
   m.add_modulo_equality(h,sum(vv),7)
  elif kind in('ASCENTS','RUNS','INVERSIONS'):
   pairs=itertools.combinations(pre,2)if kind=='INVERSIONS'else zip(pre,pre[1:]);vv=[cmp(b,a,'lt')if kind=='INVERSIONS'else cmp(a,b,'ne'if kind=='RUNS'else'lt')for a,b in pairs];m.add_modulo_equality(h,sum(vv)+(kind=='RUNS'),7)
  elif kind=='SPACES':m.add_modulo_equality(h,sum(eq(a,26)for a in pre),7)
  elif kind=='WORDSTARTS':
   spaces=[eq(a,26)for a in pre];vv=[spaces[0].Not()]
   for j in range(1,len(pre)):
    w=m.new_bool_var('wordstart');m.add_bool_and([spaces[j-1],spaces[j].Not()]).only_enforce_if(w);m.add_bool_or([spaces[j-1].Not(),spaces[j]]).only_enforce_if(w.Not());vv.append(w)
   m.add_modulo_equality(h,sum(vv),7)
  elif kind=='DISTINCT':
   vv=[]
   for a in range(27):
    hits=[eq(v,a)for v in pre];w=m.new_bool_var('seen');m.add_max_equality(w,hits);vv.append(w)
   m.add_modulo_equality(h,sum(vv),7)
  elif kind=='PRODUCTS':
   vv=[]
   for a,bv in zip(pre,pre[1:]):
    z=iv(1,729,'prod');m.add_multiplication_equality(z,[a+1,bv+1]);vv.append(z)
   m.add_modulo_equality(h,sum(vv),7)
  elif kind=='ROLLING':
   old=0
   for a in pre:
    z=iv(0,6,'rolling');m.add_modulo_equality(z,3*old+a+1,7);old=z
   m.add(h==old)
  else:raise ValueError(kind)
  rootstate=spec.get('root_state',0)
  for t,a in enumerate(row):
   n=local(b,t);p=residues[t-1]if n>=1 else rootstate//3;r=residues[t-2]if n>=2 else rootstate//3 if n==1 else rootstate%3
   rr=iv(0,4,'r_square');m.add_element(r,[0,1,4],rr);q=iv(0,2,'q');m.add_modulo_equality(q,p+2*r+rr,3)
   slot=iv(0,80,'slot');m.add(slot==3*a+q);z=iv(0,82,'base');m.add_element(slot,list(atlas(d['index'],k,n)),z)
   if t>=ALIGN[b]:
    ix=iv(0,4066,'entry_index');m.add(ix==83*h+z);out=iv(0,82,'out');m.add_element(ix,[x for hh in range(49)for x in transport(d['transport'],ALIGN[b],hh)],out)
   else:out=z
   m.add(xs[ct[b][t]]==out)
 return m,pt,xs
def solve(spec,cap):
 tick=time.monotonic();d=spec['host'];ct=spec['ct'];copies=spec.get('copies',[]);rows=[];last=time.monotonic();allowed=spec.get('keys',d['orientation_keys']);used=0
 for k in allowed:
  if time.monotonic()-tick>=cap:return dict(status='CAPPED',seconds=time.monotonic()-tick,keys=rows)
  if time.monotonic()-last>=30:disk('decode_heartbeat',False);clock('decode');last=time.monotonic()
  dom=None
  if not spec.get('root_state',0)and not spec.get('sigma'):
   rr,dom=keyroot(d,k,ct,copies);rows.append(rr)
   if rr['status']=='REJECTS':continue
  m,pt,xs=model(d,k,ct,spec,dom);err=m.validate();assert not err,err
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1222;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));solver.parameters.log_search_progress=False
  status=solver.solve(m);used+=1;st=solver.status_name(status);rows.append(dict(key=k,cp_status=st,branches=solver.num_branches,conflicts=solver.num_conflicts,seconds=solver.wall_time))
  if status in(cp_model.OPTIMAL,cp_model.FEASIBLE):
   letters=[[solver.value(a)for a in row]for row in pt];sigma=[0]*83
   for g,x in enumerate(xs):sigma[solver.value(x)]=g
   assert encode_mutant(d,k,sigma,letters,spec.get('root_state',0))==ct
   return dict(status='SAT',seconds=time.monotonic()-tick,key=k,sigma=sigma,plaintext=letters,keys=rows,exact_reencryption=True)
  if status==cp_model.UNKNOWN:return dict(status='CAPPED',seconds=time.monotonic()-tick,keys=rows)
  assert status==cp_model.INFEASIBLE,st
 return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,keys=rows,where='NECESSARY_ROOT'if not used else'EXACT_CP_SAT')
def call(tag,spec,cap,not_after=None):
 disk('before:'+tag);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag;write(ip,spec);tick=time.monotonic()
 # Child execution is serialized and supervised by the owned one-child monitor.
 r=run([PY,'-B',str(Path(__file__)),str(ip),str(op),str(cap)],tag,cap+45,not_after)
 if r['code']==0 and op.exists():out=read(op)
 else:out=dict(status='CAPPED'if r['reason']=='TIME_LIMIT'else'ERROR',seconds=time.monotonic()-tick,execution=r);write(op,out)
 dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,execution=r,sealed_before_grading=True));return out
if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1]),float(sys.argv[3])))
