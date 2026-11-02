"""Independent set/path and forced-edge matching audit; no production imports."""
import json,sys,os,subprocess,random,time,hashlib
from pathlib import Path
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[k]='1'
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';G=R/'generated';W=G/'audits';W.mkdir(exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def write(p,z):Path(p).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
def require(ok,msg):
 if not ok:raise AssertionError('FAILED_CONTROL: '+msg)
from jlp948_finalize import finalize_domains as finalizer

def recompute(packet,bank,deck,snap):
 n=83;ds=[set(d)for d in snap['before']];edge=[set(d)for d in snap['edges']];inf=snap['inferred'];alls=set(range(n))
 # Independently invert transition relations by testing all possible old sites.
 for b,ct in enumerate(packet['cipher']):
  inferred=inf[b];obs=[]
  for t,a in enumerate(inferred):
   context=inferred[max(0,t-3):t]
   obs.append({bank[(a+sum(x+1 for x in context))%27]}if a>=0 and min(context,default=0)>=0 else set(bank))
  trans=[]
  for t in range(len(ct)-1):
   a=-2 if t<3 else inferred[t-3]
   row=[]
   for p in range(n):
    q=(p-1)%n
    row.append({q}if a==-2 else set.union(*(edge[z*n+q]for z in range(27)))if a<0 else edge[a*n+q])
   trans.append(row)
  for c in set(ct):
   initial={deck.index(c)}if c in deck else ds[c].copy();fw=[];cur=initial
   for t,emitted in enumerate(ct):
    if emitted==c:cur=cur&obs[t]
    require(bool(cur),'independent empty path');fw.append(cur)
    if t<len(ct)-1:cur=set.union(*(trans[t][p]for p in cur))
   cur=fw[-1]
   for t in range(len(ct)-2,-1,-1):cur={p for p in fw[t]if trans[t][p]&cur}
   ds[c]&=cur
 occupied={p for p,c in enumerate(deck)if c>=0}
 for c in range(n):ds[c]&={deck.index(c)}if c in deck else alls-occupied
 # Separate C implementation for perfect matching; support via bitset transitive
 # closure rather than production Tarjan SCC. Balanced perfect matching only.
 rows=[];cols=[]
 for c,d in enumerate(ds):
  for p in d:rows.append(c);cols.append(p)
 mt=maximum_bipartite_matching(csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),perm_type='column')
 require(all(mt>=0),'independent matching empty')
 reach=[1<<i for i in range(2*n)]
 for c,d in enumerate(ds):
  for p in d:
   if p==mt[c]:reach[n+p]|=1<<c
   else:reach[c]|=1<<(n+p)
 for k in range(2*n):
  for i in range(2*n):
   if reach[i]>>k&1:reach[i]|=reach[k]
 return [sorted(p for p in d if p==mt[c]or(reach[n+p]>>c&1))for c,d in enumerate(ds)]

def native_input(packet,key,frac,actfrac,seed,path):
 rng=random.Random(seed);D=key['D'];ids=rng.sample(range(83),int(frac*83));deck=[c if p in ids else -1 for p,c in enumerate(D)];bank=key['read'];X=sorted(bank)[:14];Y=sorted(set(range(83))-set(bank))[:13]
 T=[];actionids=rng.sample(range(27),int(actfrac*27))
 for a in range(27):
  row=[-1 if p in X+Y else p for p in range(83)]
  if a in actionids:
   row=list(range(83))
   for x,y in key['swaps'][a]:row[x]=y;row[y]=x
  T+=row
 # Root cuts use passage classes in search; audit supplies direct true prefixes,
 # avoiding sharing production equality-union code with the checker.
 lines=[f'83 27 9 120 {seed} 3 -1',' '.join(map(str,bank)),' '.join(map(str,deck)),' '.join(map(str,T))]
 lines +=[str(len(b))+' '+' '.join(map(str,b))for b in packet['cipher']];lines+=['0 0 0 0 0'];path.write_text('\n'.join(lines)+'\n');return bank,deck

def controls():
 start=time.monotonic();cases=[]
 historical=[('R0','results/arc_tied_actions_20261102/generated/cohorts/r0_replay/inputs/r0_replay_N83_0.json','results/arc_tied_actions_20261102/generated/cohorts/r0_replay/answers/r0_replay_N83_0.json')]
 # R0 naming varies only in old owned cache; exact fallback is recorded.
 if not (ROOT/historical[0][1]).exists():historical[0]=('R0','results/arc_tied_actions_20261102/generated/inputs/r0_replay_N83_0.json','results/arc_tied_actions_20261102/generated/answers/r0_replay_N83_0.json')
 historical += [('931_'+x,f'results/joint_passages_v2_20261102/generated/inputs/{x}.json',f'results/joint_passages_v2_20261102/generated/answers/{x}.json')for x in ['plant0','plant1']]
 historical += [('935_'+x,f'results/arc_tied_actions_20261102/generated/inputs/{x}.json',f'results/arc_tied_actions_20261102/generated/answers/{x}.json')for x in ['anchor_plant0','anchor_plant1']]
 for name,ip,ap in historical:
  require((ROOT/ip).exists()and(ROOT/ap).exists(),'historical input absent '+ip)
  p=read(ROOT/ip);t=read(ROOT/ap);k=t['key'];pt=t['source']['pt'];native=W/(name+'.txt');bank,deck=native_input(p,k,1,1,948200000+len(cases),native)
  prefixes=W/(name+'_prefix.txt');prefixes.write_text('9\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b))for b in pt)+'\n');wit=W/(name+'_witness.txt');wit.write_text(' '.join(map(str,k['D'])))
  op=W/(name+'.json');proc=subprocess.run([str(G/'jlp948_audit'),str(native),str(prefixes),str(op),str(wit)],capture_output=True,text=True);require(proc.returncode==0,'historical truth lost '+name+proc.stderr)
  snap=read(op);finalizer(snap['after'],k['D']);cases.append(dict(case=name,truth_survives=True,total_domain_size=sum(map(len,snap['after'])),input=ip,answer=ap))
 p=read(ROOT/historical[-1][1]);t=read(ROOT/historical[-1][2]);k=t['key'];pt=t['source']['pt'];randoms=[]
 for i in range(20):
  seed=948210000+i;rng=random.Random(seed);native=W/f'random{i}.txt';bank,deck=native_input(p,k,[0,.2,.75,1][i%4],[.25,.6,1][i%3],seed,native)
  prefixes=W/f'random{i}_prefix.txt';prefixes.write_text('9\n'+'\n'.join(str(n)+' '+' '.join(map(str,b[:n]))for b in pt for n in [rng.randrange(len(b)+1)])+'\n');wit=W/'random_witness.txt';wit.write_text(' '.join(map(str,k['D'])))
  op=W/f'random{i}.json';proc=subprocess.run([str(G/'jlp948_audit'),str(native),str(prefixes),str(op),str(wit)],capture_output=True,text=True);require(proc.returncode==0,'random truth lost '+str(i)+proc.stderr)
  snap=read(op);expected=recompute(p,bank,deck,snap);require(expected==snap['after'],'cut domains disagree '+str(i));finalizer(snap['after'],k['D']);randoms.append(dict(seed=seed,independent_exact_domains=True,before=sum(map(len,snap['before'])),after=sum(map(len,snap['after'])),path_cuts=snap['path_cuts'],hall_cuts=snap['hall_cuts']))
 faults=[];base=[set(range(83))for _ in range(83)]
 for i in range(6):
  bad=[d.copy()for d in base]
  if i<3:bad[k['D'][i]].remove(i)
  else:
   for c in range(i):bad[c]={0}
  try:finalizer([sorted(d)for d in bad],k['D'])
  except AssertionError as e:faults.append(dict(fault=i,caught=True,reason=str(e)))
  else:raise AssertionError('FAILED_CONTROL: planted fault escaped')
 z=dict(label='LPROP_SOUND',historical=cases,random_states=randoms,planted_faults=faults,seconds=time.monotonic()-start,soundness_argument='Each v0 is a necessary reset-card path support with unions over unknown actions; intersect across bodies. All-different keeps exactly perfect-matching edges through alternating cycles. Every pruning change is trailed. Finite checks supplement this argument.');write(R/'LPROP_SOUNDNESS.json',z);print(json.dumps(z),flush=True)
if __name__=='__main__':controls()
