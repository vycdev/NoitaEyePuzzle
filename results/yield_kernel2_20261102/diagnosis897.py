"""Report-only saved895 pilot diagnosis. Does not read any new plan family."""
from runtime897 import *
from features897 import census,outcomes
checkpoint('stage1_diagnosis_before')
old=ROOT/'results/yield_kernel_20261102'
kt=read(old/'KERNELS.json')['machines']['I_ARC']
groups=collections.defaultdict(list);slots=collections.defaultdict(list)
for line in (old/'generated/pilot_packets.jsonl').open():
 p=json.loads(line);x=census(p['pt'],TREE);y=outcomes(p['S'],TREE)
 rates=np.nan_to_num(np.array(kt[str(p['forecast']['A'])]['rates'],float))
 expected=rates[x[:,12],np.minimum(x[:,1],5)]
 slots[p['plan']].append((x,y,expected));groups[p['plan']].append(p)
out={}
for plan,packets in groups.items():
 X=np.concatenate([x for x,y,p in slots[plan]]);Y=np.concatenate([y for x,y,p in slots[plan]]);P=np.concatenate([p for x,y,p in slots[plan]])
 dims={'lag4':(X[:,0]-1)//4+1,'depth':X[:,1],'run_length':X[:,2],
       'prior8':X[:,3],'prior16':X[:,4],'prior32':X[:,5],
       'gap1to4':(X[:,6]<=4).astype(int),'prior_run_length':X[:,7]}
 rec={}
 for name,col in dims.items():
  rec[name]=[]
  for b in (0,4):
   for v in sorted(set(col[X[:,12]==b].tolist())):
    z=(X[:,12]==b)&(col==v);n=int(z.sum());k=int(Y[z].sum());e=float(P[z].sum())
    rec[name].append(dict(bin=b+1,value=int(v),slots=n,ties=k,expected=e,rate=k/n,extra_ties_per_packet=(k-e)/len(packets)))
 # Joint strata allow readers to distinguish long uninterrupted runs from restarts.
 joint=collections.defaultdict(lambda:[0,0,0.])
 for x,y,p in zip(X,Y,P):
  if x[12] not in (0,4):continue
  key=(int(x[12]+1),int((x[0]-1)//4+1),int(x[1]),int(x[2]),int(x[3]),int(x[4]),int(x[5]),int(x[6]))
  a=joint[key];a[0]+=1;a[1]+=int(y);a[2]+=float(p)
 path=G/f'diagnosis_joint_{plan}.jsonl'
 with path.open('w')as f:
  for key,(n,k,e)in sorted(joint.items()):f.write(canon(dict(features=list(key),slots=n,ties=k,expected=e))+'\n')
 # Packet variance association, descriptive OLS on text-only packet summaries.
 vx=[];yb=[]
 for (x,y,p),packet in zip(slots[plan],packets):
  b=[]
  for bi in (0,4):
   z=x[:,12]==bi
   b.extend([int(((x[:,1]>=4)&z).sum()),float(x[z,5].sum()),int(((x[:,6]<=4)&z).sum())])
  vx.append(b);yb.append(packet['row']['bins'])
 V=np.array(vx,float);O=np.array(yb,float);asso={}
 for bi in (0,4):
  groups_r={}
  for name,cols in [('depth_only',[0 if bi==0 else 3]),('history_only',[1,2]if bi==0 else[4,5]),('depth_plus_history',[0,1,2]if bi==0 else[3,4,5])]:
   z=np.column_stack([np.ones(len(V)),V[:,cols]]);pr=z@np.linalg.lstsq(z,O[:,bi],rcond=None)[0]
   groups_r[name]=float(1-((O[:,bi]-pr)**2).sum()/((O[:,bi]-O[:,bi].mean())**2).sum())
  asso[str(bi+1)]=dict(variance=float(O[:,bi].var()),descriptive_R2=groups_r)
 out[plan]=dict(n=len(packets),strata=rec,joint_file=str(path.relative_to(D)),variance_association=asso)
write(D/'DIAGNOSIS.json',dict(post_hoc=True,causal_identification=False,plans_seen=list(groups),plans=out))
checkpoint('stage1_diagnosis_complete',plans=list(groups))
