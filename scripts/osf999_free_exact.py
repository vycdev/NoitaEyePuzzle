"""Exact free-map capacity optimization via complete maximal-class census.

Dominated predecessor successor sets can follow their dominators for free.
Covering the undominated sets by maximal feasible classes is equivalent to
partitioning all predecessor labels. A capped census supplies no lower bound.
"""
from osf999_common import *
from osf999_laws import successors,capacity
def compile():
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/osf999_partition.cpp'),'-o',str(G/'partition.dylib')],check=True)
 write(R/'FREE_EXACT_FREEZE999.json',dict(before_eye=True,algorithm='Remove subset-dominated successor sets. Enumerate ALL maximal feasible classes on remaining predecessor labels. Exact minimum set cover equals minimum partition. LP supplies integer-rounded dual weights checked against EVERY class; CP-SAT two workers finds/optimizes a cover with that certified lower bound. Capped enumeration never claims a lower bound.',enumeration_seconds=60,maximal_group_cap=2000000,total_seconds=240,null_total_seconds=30,source_sha256=sha(ROOT/'scripts/osf999_partition.cpp'),wrapper_sha256=sha(Path(__file__)),tiny_validation_required=True))
def exact(ct,A,tag,totalcap=240):
 from ortools.sat.python import cp_model
 import struct
 start=time.monotonic();suc=successors(ct);bits=[]
 for row in suc:
  bits.extend([sum(1<<c for c in row if c<64),sum(1<<(c-64)for c in row if c>=64)])
 lib=C.CDLL(str(G/'partition.dylib'));lib.classes999.argtypes=[C.c_void_p,C.c_int,C.c_char_p,C.c_double,C.c_uint64,C.c_void_p];st=(C.c_uint64*87)();path=G/'inputs'/f'classes_{tag}_{A}.bin';v=(C.c_uint64*166)(*bits)
 rc=lib.classes999(v,A,str(path).encode(),min(60,totalcap/3),2000000,st)
 if rc<0:return dict(label='NO_FINITE_R'if rc==-1 else'ENUMERATOR_ERROR',returncode=rc)
 nodes=list(st[4:4+st[2]]);groups=[lo|(hi<<64)for lo,hi in struct.iter_unpack('<QQ',path.read_bytes())]
 # Recheck every enumerated column against original successor sets.
 def members(mask):
  while mask:
   low=mask&-mask;yield low.bit_length()-1;mask-=low
 for mask in groups:
  union=set().union(*(suc[i]for i in members(mask)));assert len(union)<=A
 if rc==0:return dict(label='ENUMERATION_CAPPED',visits=int(st[0]),maximal_groups=len(groups),undominated=nodes,seconds=time.monotonic()-start,minimum=None,no_lower_bound=True)
 assert groups and all(any((mask>>i)&1 for mask in groups)for i in nodes)
 # An exact integer dual certificate strengthens the set-cover lower bound.
 # Float LP values only propose weights; every group inequality is then checked
 # with integer arithmetic, and the final lower bound uses integer division.
 import numpy as np
 from scipy.optimize import linprog
 from scipy.sparse import coo_matrix
 nodepos={i:j for j,i in enumerate(nodes)};ri=[];ci=[]
 for j,mask in enumerate(groups):
  for i in members(mask):ri.append(nodepos[i]);ci.append(j)
 mat=coo_matrix((np.ones(len(ri)),(ri,ci)),shape=(len(nodes),len(groups))).tocsr()
 lp=linprog(np.ones(len(groups)),A_ub=-mat,b_ub=-np.ones(len(nodes)),bounds=(0,None),method='highs',options=dict(time_limit=max(.1,min(15,totalcap-(time.monotonic()-start))),threads=1))
 scale=1000000;weights=[0]*83;dual_lb=math.ceil(len(nodes)/max(mask.bit_count()for mask in groups));dual=None
 if lp.success:
  for i,w in zip(nodes,-lp.ineqlin.marginals):weights[i]=max(0,math.floor(float(w)*scale-1e-6))
  maximum=max(sum(weights[i]for i in members(mask))for mask in groups)
  if maximum>scale:
   weights=[w*scale//maximum for w in weights]
  maximum=max(sum(weights[i]for i in members(mask))for mask in groups);assert maximum<=scale
  dual_lb=max(dual_lb,(sum(weights)+scale-1)//scale);dual=dict(weights=weights,denominator=scale,numerator=sum(weights),maximum_class_weight=maximum,ceil_bound=dual_lb,all_class_inequalities_exact=True)
 model=cp_model.CpModel();x=[model.new_bool_var('g'+str(j))for j in range(len(groups))];by={i:[]for i in nodes}
 for j,mask in enumerate(groups):
  for i in members(mask):by[i].append(x[j])
 for i in nodes:model.add(sum(by[i])>=1)
 model.add(sum(x)>=dual_lb)
 remaining=sum(1<<i for i in nodes);hint=[]
 while remaining:
  j=max(range(len(groups)),key=lambda j:(groups[j]&remaining).bit_count());hint.append(j);remaining&=~groups[j]
 hints=set(hint)
 for j,v in enumerate(x):model.add_hint(v,int(j in hints))
 model.minimize(sum(x));solver=cp_model.CpSolver();solver.parameters.num_search_workers=2;solver.parameters.max_time_in_seconds=max(.1,totalcap-(time.monotonic()-start));solver.parameters.random_seed=999031000
 status=solver.solve(model);z=dict(status=solver.status_name(status),visits=int(st[0]),maximal_groups=len(groups),undominated=nodes,census_complete=True,census_sha256=sha(path),seconds=time.monotonic()-start,dual_certificate=dual,dual_lower_bound=dual_lb)
 if status not in[cp_model.OPTIMAL,cp_model.FEASIBLE]:return dict(**z,label='SET_COVER_CAPPED',minimum=None,lower_bound=math.ceil(solver.best_objective_bound-1e-7))
 selected=[mask for j,mask in enumerate(groups)if solver.value(x[j])];mp=[-1]*83
 for i in nodes:mp[i]=next(j for j,mask in enumerate(selected)if(mask>>i)&1)
 for i in range(83):
  if mp[i]<0:
   dominator=next((n for n in nodes if suc[i]<=suc[n]),None);mp[i]=mp[dominator]if dominator is not None else 0
 used=sorted(set(mp));mp=[used.index(j)for j in mp];ub=len(used);lb=math.ceil(solver.best_objective_bound-1e-7);assert capacity(ct,dict(kind='free',map=mp,r=ub,k=1,reset=True),A)['label']=='CAPACITY_HOLDS'
 assert ub>=lb
 return dict(**z,label='EXACT_MINIMUM'if ub==lb else'BOUNDED_MINIMUM',minimum=ub if ub==lb else None,lower_bound=lb,upper_bound=ub,partition=mp,solution_count_lower_bound=1,solution_count_upper_bound='Bell(83); no uniqueness claim',selected_classes=[hex(mask)for mask in selected])
if __name__=='__main__':stage('stage1_free_exact_compile',compile)
