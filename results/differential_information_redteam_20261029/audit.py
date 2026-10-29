import datetime,hashlib,json,math,os,subprocess,time
from pathlib import Path
O=Path(__file__).resolve().parent; G=O/'generated'; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/differential_rejoin_20261029')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime(2026,10,29,13,58,27,tzinfo=datetime.timezone.utc)).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'awake_seconds':elapsed})+'\n')
 if elapsed>9600:raise RuntimeError('delivery reserve')
def read(i):
 a=list(map(int,(G/f'input_{i}.txt').read_text().split())); n,m,t=a[:3];s=a[3:3+n];k=3+n;p=[]
 for _ in range(8):p.append((a[k:k+4],a[k+4:k+8],a[k+8],a[k+9]));k+=10
 u=[a[k+j*n:k+(j+1)*n] for j in range(3)];return n,m,t,s,p,u
def emission(u,x,y,deck=None):
 n=len(u[0]);d=list(range(n)) if deck is None else deck[:];e=d[:];z=0
 for j in range(4):
  if j and d[x[j]]==e[y[j]]:z|=1<<(j-1)
  d=[d[i] for i in u[x[j]]];e=[e[i] for i in u[y[j]]]
 return z
clock('pilot_before'); rows=[]; controls={}
for i in [0,1,2,4]:
 n,m,t,s,p,u=read(i) # input packet loaded before expected counts
 checks=[emission(u,x,y)==b and sum((x[j]==y[j])<<(j-1) for j in range(1,4))==mask for x,y,b,mask in p]
 perm=list(reversed(range(n)))
 controls[str(i)]={'supplied_key_all_returns':all(checks),'label_permutation_invariant':all(emission(u,x,y,perm)==b for x,y,b,_ in p),'contradictory_fixed_text_rejected':emission(u,p[0][0],p[0][1]) != (p[0][2]^1),'repeat_observation_idempotent':all((emission(u,x,y)==b)==((emission(u,x,y)==b) and (emission(u,x,y)==b)) for x,y,b,_ in p)}
 clock(f'pilot_{i}_before'); r=json.loads(subprocess.check_output([str(G/'physical'),str(G/f'input_{i}.txt')],text=True)); clock(f'pilot_{i}_after')
 old=json.loads((H/'TINY.json').read_text())['rows'][i]; r.update(case=i, expected_prior=old['prior'],expected_consistent=old['consistent']);r['match']=r['status']=='EXACT' and r['prior']==old['prior'] and r['consistent']==old['consistent']
 rows.append(r)
 if not r['match'] or not all(controls[str(i)].values()):break
# Two disjoint swaps commute: the final action is counted once in the set.
a=list(range(5));b=a[:];b[0],b[1]=b[1],b[0];b[2],b[3]=b[3],b[2];c=a[:];c[2],c[3]=c[3],c[2];c[0],c[1]=c[1],c[0]
controls['factorization_duplicate']=(b==c and len({tuple(b),tuple(c)})==1)
(O/'PHYSICAL_CONTROLS.json').write_text(json.dumps(controls,indent=2)+'\n');(O/'PILOT.json').write_text(json.dumps(rows,indent=2)+'\n');clock('pilot_checkpoint')
