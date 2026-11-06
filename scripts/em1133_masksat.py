"""Exact projected-output SAT constructor; no full-state rejoin premise."""
from em1133_literal2 import *
from ortools.sat.python import cp_model as cp

def build(model,k,mask,n=83,A=27,fixed=None,domains=None):
 m=cp.CpModel();H=len(mask);ss=sizes(model,n,A);offs=[sum(ss[:a]) for a in range(A)];serial=itertools.count()
 def iv(lo,hi,label='v'):return m.new_int_var(int(lo),int(hi),label+str(next(serial)))
 def mod(expr,d):
  if d==1:return 0
  z=iv(0,d-1,'mod');m.add_modulo_equality(z,expr,d);return z
 def look(index,arr,lo=0,hi=None):
  z=iv(lo,n-1 if hi is None else hi,'look');m.add_element(index,arr,z);return z
 pt=[];out=[]
 for b in range(2):
  p=[iv(0,A-1,'a') for _ in range(H)];pt.append(p)
  if fixed is not None:
   for t,a in enumerate(fixed[b][:H]):m.add(p[t]==a)
  if domains:
   for start,words in domains.get(b,[]):m.add_allowed_assignments(p[start:start+len(words[0])],words)
  q=0;prev=-1;last=0;w=v=c=0;rot=[0]*A;h=0;sheet=0;row=[]
  for t,a in enumerate(p):
   space=m.new_bool_var('space'+str(next(serial)));vowel=m.new_bool_var('vowel'+str(next(serial)))
   m.add_allowed_assignments([a,space,vowel],[(j,int(j==A-1),int(j in [0,4,8,14,20])) for j in range(A)])
   if t:
    change=m.new_bool_var('change'+str(next(serial)));m.add(a!=prev).only_enforce_if(change);m.add(a==prev).only_enforce_if(change.Not())
   else:change=0
   if model in ['MATCH_TC','LAG_MATCH_TC','LIFT_TC166']:
    col=a if model=='MATCH_TC' else mod(a+prev+1,A) if model=='LAG_MATCH_TC' else mod(a+(k+1)*sheet,A)
    ix=iv(0,n*A-1);m.add(ix==col*n+q);z=look(ix,[x for r in tc_table(k,n,A) for x in r]);newq=z
    if model=='LIFT_TC166':
     ns=iv(0,1);m.add_allowed_assignments([a,sheet,ns],[(j,s,s^(j%2)) for j in range(A) for s in range(2)]) if not isinstance(sheet,int) else m.add_allowed_assignments([a,ns],[(j,sheet^(j%2)) for j in range(A)]);sheet=ns
   elif model in ['EDGE_ROTORS','WORD_ERASE']:
    z=look(a,[offs[j]+rot[j] for j in range(A)]);newrot=[]
    square=look(a,[(j+1)**2 for j in range(A)],1,A*A) if model=='EDGE_ROTORS' else None
    for j in range(A):
     own=m.new_bool_var('own'+str(next(serial)));m.add(a==j).only_enforce_if(own);m.add(a!=j).only_enforce_if(own.Not())
     if model=='EDGE_ROTORS':
      inc=iv(1,1+A*A+A*A+4*A);m.add(inc==1).only_enforce_if(own);m.add(inc==1+(j+1)*(prev+1)+square+k*j).only_enforce_if(own.Not());rn=mod(rot[j]+inc,ss[j])
     else:
      inc=1+mod(h,max(1,ss[j]-1));rj=mod(rot[j]+inc,ss[j]);temp=iv(0,ss[j]-1);m.add(temp==rj).only_enforce_if(own);m.add(temp==rot[j]).only_enforce_if(own.Not());rn=iv(0,ss[j]-1);m.add(rn==0).only_enforce_if(space);m.add(rn==temp).only_enforce_if(space.Not())
     newrot.append(rn)
    rot=newrot
    if model=='WORD_ERASE':
     hh=mod(37*h+a+1,n);nh=iv(0,n-1);m.add(nh==0).only_enforce_if(space);m.add(nh==hh).only_enforce_if(space.Not());h=nh
   else:
    choices=[];phases=[]
    for j in range(A):
     if model in ['WORD_PRISM','SINGLETON_WORD']:tag=t+(1+j%3)*w+k*j
     elif model in ['VOWEL_PRISM','SINGLETON_VOWEL']:tag=t+(1+j%3)*w+(1+j%2)*v+k*j
     elif model=='CHANGE_PRISM':tag=t+(1+j%3)*c+k*j
     elif model=='PAIR_SPECTRUM':
      sq=iv(0,A*A);m.add_multiplication_equality(sq,[prev+1,prev+1]);tag=t+(prev+1)*(j+1)+sq+k*j
     elif model in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','SINGLETON_CLOCK']:tag=t+k*j
     elif model=='POSITION_BEND':tag=t*(t+1)//2+k*j
     elif model=='RUN_CYCLE':
      tag=iv(0,H+max(ss)+4*A);same=m.new_bool_var('same'+str(next(serial)));m.add(prev==j).only_enforce_if(same);m.add(prev!=j).only_enforce_if(same.Not());m.add(tag==last+1).only_enforce_if(same);m.add(tag==t+k*j).only_enforce_if(same.Not())
     elif model=='CONTEXT_CUT':
      tag=iv(0,max(ss));same=m.new_bool_var('same'+str(next(serial)));m.add(prev==j).only_enforce_if(same);m.add(prev!=j).only_enforce_if(same.Not());m.add(tag==0).only_enforce_if(same);m.add(tag==1+mod(prev+1+k,max(1,ss[j]-1))).only_enforce_if(same.Not())
     else:raise ValueError(model)
     phase=mod(tag,ss[j]);phases.append(phase);choices.append(offs[j]+phase)
    z=look(a,choices);last=look(a,phases,0,max(ss)-1)
   row.append(z);q=z;prev=a
   nw=iv(0,H);nv=iv(0,H);nc=iv(0,H);m.add(nw==w+space);m.add(nv==v+vowel);m.add(nc==c+change);w,v,c=nw,nv,nc
  out.append(row)
 for t,equal in enumerate(mask):m.add(out[0][t]==out[1][t]) if equal else m.add(out[0][t]!=out[1][t])
 return m,pt,out

def solve(model,k,mask=MASK,n=83,A=27,cap=60,fixed=None,domains=None,hint=None):
 tick=time.monotonic();m,p,z=build(model,k,mask,n,A,fixed,domains);validation=m.validate();assert not validation,validation
 if hint:
  for b in range(2):
   for t,a in enumerate(hint[b][:len(mask)]):m.add_hint(p[b][t],a)
 solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1133;s=solver.solve(m);status=solver.status_name(s)
 if s in [cp.OPTIMAL,cp.FEASIBLE]:
  text=[[solver.value(a) for a in row] for row in p];cy=literal2(model,[k,1,0],text,n,A);assert [a==b for a,b in zip(*cy)]==mask;assert cy==encode(model,[k,1,0],text,n,A)
 else:text=None
 return dict(status='FEASIBLE' if text else 'INFEASIBLE' if s==cp.INFEASIBLE else 'CAPPED',native_status=status,seconds=time.monotonic()-tick,cap=cap,plaintext=text,variables=len(m.proto.variables),constraints=len(m.proto.constraints))

def extend_tree(pair,A=27):
 H=max(49,max(f for _,_,f in TREE)+1);parent=list(range(9*H))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,j,f in TREE:
  for t in range(f):parent[root(j*H+t)]=root(i*H+t)
 vals={}
 for b in range(2):
  for t,a in enumerate(pair[b]):
   r=root(b*H+t);assert r not in vals or vals[r]==a;vals[r]=a
 neq=collections.defaultdict(set)
 for i,j,f in TREE:neq[root(i*H+f)].add(root(j*H+f));neq[root(j*H+f)].add(root(i*H+f))
 for x in range(9*H):
  r=root(x)
  if r not in vals:
   used={vals[q] for q in neq[r] if q in vals};vals[r]=next(a for a in range(A) if a not in used)
 pt=[[vals[root(b*H+t)] for t in range(H)] for b in range(9)];assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE);return pt

def controls():
 clock('masksat_controls_before');rows=[]
 for i in range(12):
  model=['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD'][i%3];A=2;n=5+(i%2)*2;H=2+i%2;k=i%4;mask=[bool((i>>t)&1) for t in range(H)]
  # Independent exhaustive literal encodings over ALL pair strings.
  outs=[literal2(model,[k,1,0],[word],n,A)[0] for word in itertools.product(range(A),repeat=H)];exists=any([a==b for a,b in zip(x,y)]==mask for x in outs for y in outs)
  r=solve(model,k,mask,n,A,15);assert (r['status']=='FEASIBLE')==exists and r['status']!='CAPPED';rows.append(dict(case=i,model=model,n=n,A=A,H=H,exists=exists,status=r['status']))
 write(R/'MASKSAT_REDUCED1133.json',dict(cases=rows,disagreements=0))
 # Proven impossible faults: reset first outputs for A=1 must agree; and
 # identity full projected prefix followed by unequal output with A=1.
 faults=[]
 for i,mask in enumerate([[False],[True,False]]):
  model='EDGE_ROTORS';premise=dict(model=model,A=1,n=5,mask=mask,proof='With one source symbol there is one possible string; identical reset machines give identical outputs at every clock, so any unequal mask cell is impossible.')
  write(R/f'MASKSAT_FAULT_PREMISE_{i}1133.json',premise);r=solve(model,0,mask,5,1,15);assert r['status']=='INFEASIBLE';faults.append(dict(premise=premise,status=r['status']))
 # All 31 committed synthetic witnesses are fed as SAT assumptions. The
 # consumer must find each exact projected output path, without state join.
 witness=[];props=read(ROOT/'results/marathon94_1131_20261106/PROPOSALS1131.json')
 for d in props['rows']:
  for case in d['cases']:
   if case.get('mask')!='WITNESS':continue
   p=ROOT/case['artifact']['path'];assert p.is_relative_to(ROOT/'generated/m94_1131/answers') and p.name.startswith('development_');obj=read(p);r=solve(d['id'],obj['key'][0],fixed=obj['plaintext'][:2],cap=20);assert r['status']=='FEASIBLE',(d['id'],r)
   witness.append(dict(model=d['id'],case=case['case'],status=r['status'],input=pin(p)))
 assert len(witness)==31,len(witness);write(R/'MASKSAT_CONTROLS1133.json',dict(status='PASS',reduced=12,proven_faults=faults,witnesses=witness,witness_count=len(witness),Eye_reads=0))
 return rows
if __name__=='__main__':controls()
