"""Independent literal projected-plaintext oracle for the CP encoding."""
from m109_1222_decode import *
def literal(spec):
 cells=[(b,t)for b,r in enumerate(spec['ct'])for t in range(len(r))];free=[(b,t)for b,t in cells if spec['crib'][b][t]<0];out=set()
 for k in spec['keys']:
  for vals in itertools.product(spec['alphabet'],repeat=len(free)):
   pt=copy.deepcopy(spec['crib'])
   for(b,t),a in zip(free,vals):pt[b][t]=a
   if any(pt[b][t+off]!=pt[c][u+off]for b,t,c,u,n in spec.get('copies',[])for off in range(n)):continue
   sites0=encode(spec['host'],k,list(range(83)),pt);ff={};bb={};ok=True
   for xs,ys in zip(sites0,spec['ct']):
    for x,y in zip(xs,ys):
     if(x in ff and ff[x]!=y)or(y in bb and bb[y]!=x):ok=False;break
     ff[x]=y;bb[y]=x
    if not ok:break
   if ok:out.add((k,tuple(pt[b][t]for b,t in cells)))
 return out
def cp_projected(spec):
 out=set()
 for k in spec['keys']:
  m,pt,xs=model(spec['host'],k,spec['ct'],spec);flat=sum(pt,[])
  for a in flat:m.add_allowed_assignments([a],[(v,)for v in spec['alphabet']])
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=30;solver.parameters.random_seed=1222
  while True:
   status=solver.solve(m)
   if status==cp_model.INFEASIBLE:break
   assert status in(cp_model.OPTIMAL,cp_model.FEASIBLE),solver.status_name(status)
   vals=tuple(solver.value(a)for a in flat);out.add((k,vals));neq=[]
   for a,v in zip(flat,vals):
    w=m.new_bool_var('block_projection');m.add(a!=v).only_enforce_if(w);neq.append(w)
   m.add_bool_or(neq)
 return out
def controls(d):
 rows=[]
 for j in range(4):
  disk('literal_oracle:'+d['name']);rng=random.Random(1222330000+d['order']*10+j);pt=[[rng.randrange(2)for _ in range(ALIGN[b]+3)]for b in range(2)];pt[1][ALIGN[1]:]=pt[0][ALIGN[0]:];k=rng.randrange(3);sig=rng.sample(range(83),83);ct=encode(d,k,sig,pt);crib=copy.deepcopy(pt)
  for b in range(2):
   for t in(ALIGN[b]-1,ALIGN[b],ALIGN[b]+1):crib[b][t]=-1
  copies=[(0,ALIGN[0],1,ALIGN[1],3)]if j%2 else[]
  if j==3:ct[1][-1]=(ct[1][-1]+1)%83
  spec=dict(host=d,ct=ct,crib=crib,keys=[0,1,2],alphabet=[0,1],copies=copies);expect=literal(spec);got=cp_projected(spec);assert got==expect,(j,len(got),len(expect));rows.append(dict(case=j,status='PASS',projected_complete_key_plaintext_classes=len(got),literal_choices=3*2**6,crosses_entrance=True))
 dump('ORACLE1222_'+d['name'],dict(utc=utc(),rows=rows,complete_projected_keysets_agree=True))
 return rows
