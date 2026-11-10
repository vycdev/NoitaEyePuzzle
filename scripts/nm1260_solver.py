"""Names-unknown TC puzzle solver; all output certificates use exact replay."""
from nm1260_convert import *
from nm1260_soft import joint_relax,hard,bootstrap
from scipy.optimize import linear_sum_assignment

def name_alternatives(Q,limit=16):
 """Best assignment and low-margin single-edge exclusion alternatives."""
 cost=-np.log(np.maximum(Q,1e-250));q=linear_sum_assignment(cost)[1];out=[q.tolist()];rank=np.sort(Q,axis=1);order=np.argsort(rank[:,-1]-rank[:,-2],kind='stable')
 choices=[]
 for g in order[:min(len(Q),limit-1)]:
  c=cost.copy();c[g,q[g]]=1e9;qq=linear_sum_assignment(c)[1];choices.append((float(cost[np.arange(len(Q)),qq].sum()),qq.tolist()))
 for _,qq in sorted(choices):
  if qq not in out:out.append(qq)
 return out[:limit]

def solve(p,output):
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);probs=None;Q=None;meta={};rounded={}
 if 'fixed_q' in p:
  unknown=set(range(a))-{int(k) for k in p.get('fixed_actions',{})}-{0}
  if unknown:probs,meta=relax(p,min(120,p['cap']*.4),seed=1254,max_iterations=240)
  else:probs=np.eye(n)[np.asarray([p['fixed_actions'][str(j)] for j in range(a)])]
  Q=np.eye(n)[p['fixed_q']]
 else:probs,Q,meta=joint_relax(p,min(p.get('soft_seconds',240),p['cap']*.45),max_iterations=p.get('soft_iterations',480))
 np.save(str(output)+'.marginals.npy',probs);np.save(str(output)+'.names.npy',Q);write(str(output)+'.soft.json',meta)
 q=p.get('fixed_q',hard(Q));pp=dict(p,fixed_q=q);key,rounded=round_tables(pp,probs,output)
 if not key and 'fixed_q' not in p:
  for alt in name_alternatives(Q)[1:]:
   key=replay(p,rounded['best_T'],alt)
   if key:rounded['stage']='name_beam';break
 if key:
  model.verify(p,key);out=dict(status='SAT',reason='EXACT_LEGAL_ALL_BODY_REPLAY',keys=[key],rounding=rounded,soft=meta,seconds=time.monotonic()-start,complete=False)
 elif len(p.get('fixed_actions',{}))==a and 'fixed_q' in p:
  out=dict(status='UNSAT',reason='SUPPLIED_KEY_REPLAY_MISMATCH',keys=[],rounding=rounded,soft=meta,seconds=time.monotonic()-start,complete=True)
 else:
  out=exact(p,output,probs,rounded,Q);out.update(rounding=rounded,soft=meta)
 write(output,out);return out

if __name__=='__main__':
 p=read(sys.argv[2])
 if sys.argv[1]=='tiny':
  from nm1260_checks import tiny
  out=tiny(p,sys.argv[3])
 elif sys.argv[1]=='partial':
  from nm1260_partial import solve_partial
  out=solve_partial(p,sys.argv[3])
 else:out=solve(p,sys.argv[3])
 print(out['status'],round(out['seconds'],3),flush=True)
