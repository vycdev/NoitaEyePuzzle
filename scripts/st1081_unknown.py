"""Exact finite-field gear-table constraints, no language pruning.
Every legal quotient naming/table/reset gives a satisfying assignment; callbacks
save one constructive key per full plaintext class. Caps never prove absence.
"""
from st1081_engine import *
from ortools.sat.python import cp_model

def forward(w,pt,n=83):
 out=[]
 for r in pt:
  s=w['key'];row=[]
  for a in r:s=(s+(a+1)*w['c'][s])%n;row.append(w['naming'][s])
  out.append(row)
 return out

def constraints(ct,arm,n=83,A=27,fixed=None,gauge=True):
 md=cp_model.CpModel();labels=sorted(set(sum(ct,[])));M=len(labels);ix={y:i for i,y in enumerate(labels)};out={y:set()for y in labels}
 for r in ct:
  for x,y in zip(r,r[1:]):out[x].add(y)
 active=[y for y in labels if out[y]];values=[v for v in range(1,n)if math.gcd(v,n)==1 and (arm=='C82' or v<=A)];p={y:md.new_int_var(0,n-1,f'p{y}')for y in labels};h={y:md.new_int_var_from_domain(cp_model.Domain.from_values(values),f'h{y}')for y in active};q=md.new_int_var(0,n-1,'q');hr=md.new_int_var_from_domain(cp_model.Domain.from_values(values),'hr');md.add_all_different(list(p.values()))
 if fixed is not None:
  for y in active:md.add_element(p[y],fixed,h[y])
  md.add_element(q,fixed,hr)
 elif gauge:
  anchor=next(y for y in labels if y in h);md.add(p[anchor]==0)
  if arm=='C82':md.add(h[anchor]==1)
 # h is the reciprocal multiplier: (target-source)*h in1..A.
 legal=[(d,hv)for d in range(1,n)for hv in values if 1<=d*hv%n<=A]
 edges=sorted({(x,y)for r in ct for x,y in zip(r,r[1:])});diff={}
 def arc(u,v,hv,tag):
  d=md.new_int_var(0,n-1,'d'+tag);raw=md.new_int_var(1,2*n-1,'raw'+tag);md.add(raw==v-u+n);md.add_modulo_equality(d,raw,n);md.add_allowed_assignments([d,hv],legal);return d
 for x,y in edges:diff[x,y]=arc(p[x],p[y],h[x],str(x)+'_'+str(y))
 starts=sorted({r[0]for r in ct if r});rd={y:arc(q,p[y],hr,'r_'+str(y))for y in starts}
 for y in active:
  eq=md.new_bool_var('reset_is_'+str(y));md.add(q==p[y]).only_enforce_if(eq);md.add(q!=p[y]).only_enforce_if(eq.Not());md.add(hr==h[y]).only_enforce_if(eq)
 return md,p,h,q,hr,labels,out

def run(ct,arm,label,cap=60,limit=65536,n=83,A=27,fixed=None,gauge=True):
 clock('unknown_before_call',arm=arm,label=label,cap=cap);tick=time.monotonic();ip=G/'inputs'/f'{label}.json';write(ip,dict(ciphertext=ct,arm=arm,n=n,A=A,fixed=fixed,gauge=gauge));md,p,h,q,hr,labels,out=constraints(ct,arm,n,A,fixed,gauge);build=time.monotonic()-tick;sv=cp_model.CpSolver();sv.parameters.num_search_workers=1;sv.parameters.max_time_in_seconds=max(.001,cap-build);sv.parameters.enumerate_all_solutions=True
 class Save(cp_model.CpSolverSolutionCallback):
  def __init__(self):super().__init__();self.seen=set();self.witnesses=[];self.overflow=False;self.raw=0
  def on_solution_callback(self):
   self.raw+=1;pos={y:self.value(p[y])for y in labels};hv={y:self.value(h[y])for y in h};qq=self.value(q);hh=self.value(hr);cc=[1]*n
   for y in h:cc[pos[y]]=pow(hv[y],-1,n)
   cc[qq]=pow(hh,-1,n);sig=[-1]*n
   for y,v in pos.items():sig[v]=y
   remaining=[y for y in range(n)if y not in pos];it=iter(remaining)
   for j in range(n):
    if sig[j]<0:sig[j]=next(it)
   pt=[]
   for r in ct:
    s=qq;row=[]
    for y in r:
     v=pos[y];k=(v-s)*pow(cc[s],-1,n)%n;assert 1<=k<=A;row.append(k-1);s=v
    pt.append(row)
   key=tuple(map(tuple,pt))
   if key in self.seen:return
   if len(self.witnesses)>=limit:self.overflow=True;self.stop_search();return
   self.seen.add(key);w=dict(key=qq,naming=sig,c=cc,text=pt);assert forward(w,pt,n)==ct;self.witnesses.append(w)
 cb=Save();status=sv.solve(md,cb);name=sv.status_name(status);complete=name in ['OPTIMAL','INFEASIBLE'];obj=dict(status='COMPLETE'if complete and not cb.overflow else'UNRESOLVED_STORAGE'if cb.overflow else'UNRESOLVED_TIME',cp_status=name,build_seconds=build,raw_assignments=cb.raw,branches=sv.num_branches,conflicts=sv.num_conflicts,witnesses=cb.witnesses);op=G/'outputs'/f'{label}.json';write(op,obj);call=dict(arm=arm,label=label,seconds=time.monotonic()-tick,status=obj['status'],classes=len(cb.witnesses)if obj['status']=='COMPLETE'else None,saved_classes=len(cb.witnesses),input=pin(ip),output=pin(op),cap=cap,storage_cap=limit);print('UNKNOWN_CALL',arm,label,obj['status'],len(cb.witnesses),round(call['seconds'],3),flush=True)
 with(G/'UNKNOWN_CALLS1081.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 return obj,call

def oracle(ct,n,A,arm):
 # Enumerates every naming and table. Local table factorization avoids an
 # artificial factorial/table Cartesian loop but expands every legal table.
 labels=sorted(set(sum(ct,[])));classes=set();legalkeys=0;values=[v for v in range(1,n)if math.gcd(v,n)==1 and (arm=='C82' or v<=A)]
 for perm in itertools.permutations(range(n)):
  pos={y:perm[y]for y in range(n)}
  for q in range(n):
   legal={s:list(values)for s in range(n)}
   for r in ct:
    s=q
    for y in r:
     t=pos[y];legal[s]=[h for h in legal[s]if 1<=(t-s)*h%n<=A];s=t
   if any(not v for v in legal.values()):continue
   used=sorted({q}|{pos[x]for r in ct for x in r[:-1]})
   for hs in itertools.product(*(legal[s]for s in used)):
    hd=dict(zip(used,hs));pt=[]
    for r in ct:
     s=q;row=[]
     for y in r:t=pos[y];row.append((t-s)*hd[s]%n-1);s=t
     pt.append(tuple(row))
    classes.add(tuple(pt));legalkeys+=math.prod(len(legal[s])for s in range(n)if s not in used)
 return classes,legalkeys

# Shared two-slot blocking locks cover both the explicit graph adapter and CP.
_raw_run=run
def run(*args,**kwargs):
 import fcntl
 fd=os.open(G/'tmp/worker0.lock',os.O_CREAT|os.O_RDWR,0o600)
 try:
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:
   os.close(fd);fd=os.open(G/'tmp/worker1.lock',os.O_CREAT|os.O_RDWR,0o600);fcntl.flock(fd,fcntl.LOCK_EX)
  return _raw_run(*args,**kwargs)
 finally:os.close(fd)

def run_restricted(model_name,ct,label,cap=300):
 """Exact specialization when every h entry is supplied; same legal set."""
 return solve(model_name,ct,label,cap=cap)
