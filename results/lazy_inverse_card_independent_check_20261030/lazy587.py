"""Independent one-worker lazy inverse-card CP-SAT baseline, synthetic only."""
import itertools as it,json,time,sys
from pathlib import Path
from ortools.sat.python import cp_model
from evaluate587 import source,canonical
R=Path(__file__).parent
class Model:
 def __init__(self,pkt):
  self.pkt=pkt;p=pkt['params'];n=p['n'];a=p['a'];self.n=n;self.a=a;M=self.m=cp_model.CpModel()
  def var(name):return M.new_int_var(0,n-1,name)
  self.S=[var(f'S{x}') for x in range(n)];self.R=[var(f'R{j}') for j in range(a)]
  M.add_all_different(self.S);M.add_all_different(self.R)
  pairs=list(it.combinations(range(n),2));domain=set()
  for recipe in it.product(pairs,repeat=p['m']):
   q=list(range(n))
   for x,y in recipe:q[x],q[y]=q[y],q[x]
   domain.add(tuple(q))
  self.T=[[var(f'T{j}_{x}') for x in range(n)] for j in range(a)]
  self.U=[[var(f'U{j}_{x}') for x in range(n)] for j in range(a)]
  for j in range(a):
   M.add_allowed_assignments(self.T[j],sorted(domain))
   for x in range(n):M.add_element(self.T[j][x],self.S,self.U[j][x])
   M.add_all_different(self.U[j])
   for k in range(a):
    z=var(f'nodouble{j}_{k}');M.add_element(self.R[k],self.U[j],z);M.add(z!=self.R[j])
  self.uflat=[v for row in self.U for v in row]
  self.P=[[M.new_int_var(0,a-1,f'p{b}_{t}') for t in range(len(row))] for b,row in enumerate(pkt['ciphertext'])]
  self.flat=[v for row in self.P for v in row];M.add(self.flat[0]==0);high=0
  for i,v in enumerate(self.flat[1:],1):
   M.add(v<=high+1);new=M.new_int_var(0,a-1,f'max{i}');M.add_max_equality(new,[high,v]);high=new
  self.paths={};self.reads=set();self.steps=0
  for b,row in enumerate(pkt['ciphertext']):
   for t in range(min(7,len(row))):self.add_read(b,t)
  self.source_support()
 def add_read(self,b,t):
  if (b,t) in self.reads:return
  M=self.m;n=self.n;card=self.pkt['ciphertext'][b][t];path=self.paths.setdefault((b,card),[card])
  for k in range(len(path)-1,t):
   nxt=M.new_int_var(0,n-1,f'path{b}_{card}_{k+1}');idx=M.new_int_var(0,n*self.a-1,f'pathidx{b}_{card}_{k}')
   M.add(idx==n*self.P[b][k]+nxt);M.add_element(idx,self.uflat,path[-1]);path.append(nxt);self.steps+=1
  M.add_element(self.P[b][t],self.R,path[t]);self.reads.add((b,t))
 def source_support(self):
  M=self.m;P=self.P;p=self.pkt['params'];a=self.a;opens=[0]*9;k=0
  for i in range(9):
   for j in range(i+1,9):
    t=p['prefix'][k];k+=1;opens[i]=max(opens[i],t);opens[j]=max(opens[j],t)
    for x in range(t):M.add(P[i][x]==P[j][x])
    M.add(P[i][t]!=P[j][t])
  forks={t:children for t,group,children in p['forks']};edits={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
  for t in range(6):
   base=M.new_int_var(0,a-1,f'base{t}');children=forks.get(t,[])
   labels=[M.new_int_var(0,a-1,f'fork{t}_{j}') for j in range(len(children))]
   if labels:M.add_all_different(labels)
   expect=[base]*9
   for group,v in zip(children,labels):
    for b in group:expect[b]=v
   options=edits.get(t,[[]]);choose=[M.new_bool_var(f'edit{t}_{j}') for j in range(len(options))];M.add_exactly_one(choose)
   for selected,child in zip(choose,options):
    for b in range(9):
     if b not in child and t<=opens[b]:M.add(P[b][t]==expect[b]).only_enforce_if(selected)
    for b in child[1:]:M.add(P[b][t]==P[child[0]][t]).only_enforce_if(selected)
  m=p['motif_min'];child=M.new_int_var(0,2,'last_edit_child');tokens=[M.new_int_var(0,a-1,f'motif{k}') for k in range(m)]
  for b,offset in zip((1,2),p['motif_offsets']):
   start=M.new_int_var(6,len(P[b])-m-offset,f'start{b}')
   for shift in (0,offset):
    for k,token in enumerate(tokens):
     idx=M.new_int_var(6,len(P[b])-1,f'idx{b}_{shift}_{k}');M.add(idx==start+shift+k)
     obs=M.new_int_var(0,a-1,f'obs{b}_{shift}_{k}');M.add_element(idx,P[b],obs)
     if shift==0 and k==0:
      edited=M.new_bool_var(f'exempt{b}');at6=M.new_bool_var(f'at6_{b}');same=M.new_bool_var(f'child{b}')
      M.add(idx==6).only_enforce_if(at6);M.add(idx!=6).only_enforce_if(at6.Not())
      M.add(child==b).only_enforce_if(same);M.add(child!=b).only_enforce_if(same.Not())
      M.add_bool_and([at6,same]).only_enforce_if(edited);M.add_bool_or([at6.Not(),same.Not(),edited]);M.add(obs==token).only_enforce_if(edited.Not())
     else:M.add(obs==token)
 def size(self):
  return dict(variables=len(self.m.proto.variables),constraints=len(self.m.proto.constraints),enforced_reads=len(self.reads),path_steps=self.steps,tracked_cards=len(self.paths))
def physical(pkt,text,R,U):
 result=[];k=0
 for row in pkt['ciphertext']:
  d=list(range(pkt['params']['n']));got=[]
  for _ in row:
   j=text[k];k+=1;got.append(d[R[j]]);d=[d[x] for x in U[j]]
  result.append(got)
 return result

def main(tag,seed,budget=59.8,whole=74):
 start=time.monotonic();path=R/'generated'/'n11'/f'packet{tag}.input.json';pkt=json.loads(path.read_text());p=pkt['params'];model=Model(pkt);M=model.m;initial=model.size();trace=[];classes=[];calls=[];native=0.;complete=False
 assert not M.validate(),M.validate()
 def checkpoint():
  snap=dict(tag=tag,seed=seed,complete=False,positive_classes=len(classes),classes=classes,calls=calls,refinements=len(trace),trace=trace,initial_size=initial,final_size=model.size(),native_seconds=native,wall_seconds=time.monotonic()-start)
  (R/'generated'/'n11'/f'{tag}.progress.json').write_text(json.dumps(snap,indent=2,sort_keys=True)+'\n')
 checkpoint()
 while native<budget and time.monotonic()-start<whole:
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=seed
  solver.parameters.max_time_in_seconds=min(budget-native,whole-(time.monotonic()-start))
  if solver.parameters.max_time_in_seconds<=0:break
  status=solver.solve(M);native+=solver.wall_time;calls.append({'status':solver.status_name(status),'native_seconds':solver.wall_time,'size':model.size()})
  if status==cp_model.INFEASIBLE:complete=True;break
  if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
  text=tuple(solver.value(v) for v in model.flat);assert text==canonical(text)
  rr=[solver.value(v) for v in model.R];uu=[[solver.value(v) for v in row] for row in model.U]
  assert all(uu[j][rr[k]]!=rr[j] for j in range(model.a) for k in range(model.a))
  got=physical(pkt,text,rr,uu);added=[]
  for b,(obs,want) in enumerate(zip(got,pkt['ciphertext'])):
   for t,(x,y) in enumerate(zip(obs,want)):
    if x!=y:
     assert (b,t) not in model.reads;model.add_read(b,t);added.append([b,t]);break
  if added:
   trace.append(dict(text=text,R=rr,U=uu,added=added));checkpoint();continue
  texts=[];k=0
  for length in p['lengths']:texts.append(text[k:k+length]);k+=length
  likelihood=source(p,tuple(texts));assert likelihood>0
  classes.append(dict(text=text,R=rr,U=uu,source=str(likelihood)));M.add_forbidden_assignments(model.flat,[text]);checkpoint()
 out=dict(tag=tag,seed=seed,complete=complete,positive_classes=len(classes),classes=classes,calls=calls,refinements=len(trace),trace=trace,initial_size=initial,final_size=model.size(),native_seconds=native,wall_seconds=time.monotonic()-start)
 (R/'generated'/'n11'/f'{tag}.output.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('trace','classes','calls')}),flush=True)
if __name__=='__main__':main(int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]))
