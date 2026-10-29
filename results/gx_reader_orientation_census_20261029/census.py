import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import sys,json,hashlib,datetime,time,math,itertools,statistics,random
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import beta
from physical import Machine
import audit
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; G=O/'generated'; ROOT=O.parents[1]
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029')
START=datetime.datetime.fromisoformat('2026-10-29T19:12:32+00:00'); CAP=10800
OPEN=[24,24,24,5,9,5,20,20,20]; CL=['copied_aligned','copied_misaligned','one_copied','background']; BINS=['1-4','5-8','9-16','17-32']
def clock(s):
 n=datetime.datetime.now(datetime.timezone.utc); elapsed=(n-START).total_seconds(); assert elapsed<CAP-1
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=n.isoformat(),charged_awake_seconds=elapsed,remaining=CAP-elapsed))+'\n')
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def pin(p):
 b=Path(p).read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inputs():
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); proto=json.loads((ROOT/'results/s2_provenance_attribution_20261029/PROTOCOL.json').read_text()); pins=[]
 for name in ['pilot_packets.jsonl','pilot_scores.jsonl']:
  p=OLD/'generated'/name; got=pin(p); exp=next(x for x in manifest['files'] if x['path']==str(p)); prior=next(x for x in proto['inputs'] if x['path'].endswith('/'+name)); assert all(got[k]==exp[k]==prior[k] for k in ('bytes','sha256'));pins.append(got)
 return pins
def provenance(q):
 p=[[None]*len(s) for s in q['pt']];be=[[False]*len(s) for s in q['pt']];ow=[[False]*len(s) for s in q['pt']]
 for e in q['baseline_events']:
  for k,a in enumerate(e['tokens']):
   i=e['body'];t=e['at']+k;p[i][t]=(e.get('phrase',0),e['source']+k)
 for e in q['edits']:
  for i in e['members']:
   for k in range(e['L']):
    t=e['at']+k;ow[i][t]|=p[i][t]!=None;be[i][t]=True;p[i][t]=None;assert q['pt'][i][t]==e['tokens'][k]
 return p,be,ow
def cc(a,b):return ('copied_aligned' if a==b else 'copied_misaligned') if a is not None and b is not None else ('one_copied' if (a is None)!=(b is None) else 'background')
def simulate(q):
 k=q['key'];A=len(k['read']);pi=k.get('pi',list(range(A)));machine=Machine(k);tr=[];out=[]
 for seq in q['pt']:
  deck=np.array(k['deck'],dtype=np.int16);h=[A]*k.get('H',0);ds=[];rs=[];cs=[]
  for a in seq:
   p=pi[a]; r=k['read'][p];ds.append(deck.copy());rs.append(r);cs.append(int(deck[r]));U=np.asarray(machine.action(h,p));deck=deck[U]
   if h:h=h[1:]+[p]
  tr.append((np.array(ds),np.array(rs)));out.append(cs)
 assert out==q['S']
 return tr

def packet(q, records=False):
 tr=simulate(q);p,be,ow=provenance(q);n=len(q['key']['deck']);assert n==83
 bank=[]
 for i,(_,r) in enumerate(tr):bank.append(np.bincount(r[OPEN[i]:],minlength=n)/len(r[OPEN[i]:]))
 rows=[]
 for i,j in itertools.combinations(range(9),2):
  end=min(len(q['S'][i]),len(q['S'][j]));d=next((t for t in range(end) if q['S'][i][t]!=q['S'][j][t]),end)
  if not 0<d<end:continue
  for t in range(d+1,min(end,d+33)):
   di=tr[i][0][t];dj=tr[j][0][t];delta=np.argsort(di)[dj];ri=int(tr[i][1][t]);rj=int(tr[j][1][t]);F=int(np.count_nonzero(delta==np.arange(n)));same=ri==rj;ret=int(delta[rj]==ri);assert ret==int(q['S'][i][t]==q['S'][j][t])
   un=F/83 if same else (83-F)/(83*82);marg=float(np.dot(bank[i][delta],bank[j]));lag=t-d;bn=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3
   rows.append(dict(i=i,j=j,t=t,lag=lag,bin=BINS[bn],copy=cc(p[i][t],p[j][t]),same=same,ri=ri,rj=rj,F=F,ret=ret,uniform=un,bank=marg,weighted_fixed=float(np.dot(bank[i]*bank[j],delta==np.arange(n))),be_i=be[i][t],be_j=be[j][t],ow_i=ow[i][t],ow_j=ow[j][t],delta=delta.tolist() if records else None))
 assert sum(x['ret'] for x in rows)==q['values']['S2']
 out={k:q[k] for k in ('id','trial','control','source_level','language','source_hash','base_key_hash','key_hash')};out.update(opportunities=len(rows),observed=sum(x['ret'] for x in rows),early=sum(x['ret'] for x in rows if x['lag']<=8),uniform=sum(x['uniform'] for x in rows),bank=sum(x['bank'] for x in rows),body_frequencies=[x.tolist() for x in bank],body_concentration=[float(np.dot(x,x)) for x in bank])
 out['strata']={}
 for axis,vals in [('reader',['same','different']),('copy',CL),('lag',BINS)]:
  for v in vals:
   rr=[x for x in rows if ((('same' if x['same'] else 'different') if axis=='reader' else x[axis if axis=='copy' else 'bin'])==v)]
   out['strata'][axis+'|'+v]=dict(n=len(rr),observed=sum(x['ret'] for x in rr),uniform=sum(x['uniform'] for x in rr),bank=sum(x['bank'] for x in rr),F_sum=sum(x['F'] for x in rr),weighted_fixed_sum=sum(x['weighted_fixed'] for x in rr),reader_i=dict(Counter(str(x['ri']) for x in rr)),reader_j=dict(Counter(str(x['rj']) for x in rr)))
 return out,rows

def tail(k,n):return sum(math.comb(n,j) for j in range(k,n+1))/2**n
def tests(rows):
 out=[]
 for lev in ['S0','S1']:
  z=[x for x in rows if x['source_level']==lev];groups=defaultdict(dict)
  for x in z:groups[(x['trial'],x['language'])][x['control']]=x
  assert len(groups)==32 and all(len(v)==2 for v in groups.values())
  dif=[(v[True]['observed']-v[True]['uniform'])-(v[False]['observed']-v[False]['uniform']) for v in groups.values()]; nz=[v for v in dif if abs(v)>1e-12];pos=sum(v>0 for v in nz);p=tail(pos,len(nz));out.append(dict(level=lev,groups=32,positive=pos,negative=len(nz)-pos,ties=32-len(nz),p=p,mean_difference=statistics.mean(dif),median_difference=statistics.median(dif)))
 order=sorted(range(2),key=lambda i:out[i]['p']); threshold=[.005,.01];continue_test=True
 for rank,i in enumerate(order):
  reject=continue_test and out[i]['p']<=threshold[rank];continue_test=reject;out[i].update(holm_threshold=threshold[rank],reject=reject,holm_adjusted=min(1,max(out[order[j]]['p']*(2-j) for j in range(rank+1))))
 return out

def fixture():
 for n in range(2,8):
  for d in itertools.permutations(range(n)):
   F=sum(d[i]==i for i in range(n)); same=sum(d[i]==i for i in range(n))/n; different=sum(d[j]==i for i in range(n) for j in range(n) if i!=j)/(n*(n-1));assert abs(same-F/n)<1e-14 and abs(different-(n-F)/(n*(n-1)))<1e-14
   a=np.arange(1,n+1,dtype=float);a/=a.sum();b=a[::-1]; assert abs(sum(a[d[j]]*b[j] for j in range(n))-np.dot(a[list(d)],b))<1e-14
 for n in range(1,13):
  for k in range(n+1):assert abs(tail(k,n)-sum(sum(bits)>=k for bits in itertools.product([0,1],repeat=n))/2**n)<1e-14
 assert tail(0,0)==1 and 2*tail(32,32)<.01
 assert cc((1,2),(1,2))==CL[0] and cc((1,2),(1,3))==CL[1] and cc(None,(1,3))==CL[2] and cc(None,None)==CL[3]
 q={'pt':[[0,1,0],[0,1,0]],'baseline_events':[dict(body=0,at=1,source=5,tokens=[1]),dict(body=1,at=1,source=5,tokens=[1])],'edits':[dict(members=[1],at=1,L=1,tokens=[1])]};p,b,o=provenance(q);assert p[0][1]==(0,5) and p[1][1] is None and b[1][1] and o[1][1]
 # Paired geometric fixture: aligned and uniform orientations under a fixed permutation with F=0.
 rng=random.Random(261000000);strong=selfnull=0;N=2048
 for rep in range(N):
  ds=[];ns=[]
  for group in range(32):
   # Same 64 distinct-reader opportunities per group; cyclic Delta. Strong aligns at .25, uniform at 1/82.
   strong_hits=sum(rng.random()<.25 for _ in range(64)); baseline=sum(rng.randrange(82)==0 for _ in range(64));other=sum(rng.randrange(82)==0 for _ in range(64));ds.append(strong_hits-baseline);ns.append(other-baseline)
  for x,target in [(ds,'s'),(ns,'n')]:
   nz=[v for v in x if v];pv=tail(sum(v>0 for v in nz),len(nz)); hit=pv<=.005
   if target=='s':strong+=hit
   else:selfnull+=hit
 low=float(beta.ppf(.05,strong,N-strong+1)) if strong else 0
 return dict(permutations=sum(math.factorial(n) for n in range(2,8)),exhaustive_sign_n_max=12,tied_floor_at_32=tail(32,32),classes_and_BE3=True,replicates=N,strong_detection=strong/N,strong_one_sided_95_lower=low,self_null_rate=selfnull/N,capability=strong/N>=.8 and low>=.8,fixture_description='32 paired groups, 64 different-reader opportunities per group; cyclic derangement, strong orientation 25% aligned vs 1/82 uniform, independently randomized; self-null uses two uniform draws. Fixtures are not GX effects.')

def load():
 with (OLD/'generated/pilot_packets.jsonl').open() as f:qs=[json.loads(l) for l in f if '"GX"' in l]
 qs=[q for q in qs if q['mechanism']=='GX' and q['source_level'] in ('S0','S1')];assert len(qs)==128
 for lev in ['S0','S1']:
  for ctrl in [False,True]:
   x=[q for q in qs if q['source_level']==lev and q['control']==ctrl];assert len(x)==32 and Counter(q['language'] for q in x)=={'en':16,'fi':16}
 return qs

def agg(rows):
 out={}
 for lev in ['S0','S1']:
  for ctrl in [False,True]:
   rr=[x for x in rows if x['source_level']==lev and x['control']==ctrl];name=lev+('_control' if ctrl else '_study');z={}
   for key in ['opportunities','observed','early','uniform','bank']:
    vals=[x[key] for x in rr];z[key]=dict(mean=statistics.mean(vals),median=statistics.median(vals))
   for key in ['residual','bank_minus_uniform','observed_minus_bank']:
    vals=[(x['observed']-x['uniform'] if key=='residual' else x['bank']-x['uniform'] if key=='bank_minus_uniform' else x['observed']-x['bank']) for x in rr];z[key]=dict(mean=statistics.mean(vals),median=statistics.median(vals))
   z['strata']={}
   for sk in rr[0]['strata']:
    z['strata'][sk]={}
    for k in ('n','observed','uniform','bank','F_sum','weighted_fixed_sum'):
     vals=[x['strata'][sk][k] for x in rr];z['strata'][sk][k]=dict(mean=statistics.mean(vals),median=statistics.median(vals))
   out[name]=z
 return out

def main():
 clock('input and instrument start');pins=inputs();save(O/'ALLOWLIST.json',dict(inputs=pins,manifest=pin(OLD/'GENERATED_MANIFEST.json'),protocol=pin(ROOT/'results/s2_provenance_attribution_20261029/PROTOCOL.json'),key_definitions=[pin(O/'physical.py'),pin(O/'physical214.py')],notes=['notes/S2_PROVENANCE_ATTRIBUTION_20261029.md','notes/SOURCE_AGREEMENT_INVERSION_20261029.md'],historical_attribution='Only named generated attribution file after seal if present',other='No Eye or private fixture access.'));q=load();f=fixture();save(O/'CAPABILITY.json',f);assert f['capability'];save(O/'REHEARSAL.json',audit.rehearsal(G/'rehearsal'));clock('instrument and failure-route rehearsal checkpoint')
 pilot=[];start=time.monotonic()
 for lev in ['S0','S1']:
  for lang in ['en','fi']:
   groups=sorted(set(x['trial'] for x in q if x['source_level']==lev and x['language']==lang))[:2]
   for x in q:
    if x['source_level']==lev and x['language']==lang and x['trial'] in groups:
     a,b=packet(x,True); ind=audit.independent(x,{(r['i'],r['j'],r['t']):r for r in b});assert all(a[k]==ind[k] for k in ('observed','early','opportunities'));pilot.append(a)
 assert len(pilot)==16;dt=time.monotonic()-start;save(O/'PILOT.json',dict(packets=16,groups=8,elapsed_seconds=dt,projected_full_seconds=dt*8,closeout_reserve_seconds=1500,pass_runtime=dt*8+1500<CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()));assert dt*8+1500<CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();clock('pilot checkpoint')
 protocol=dict(start=str(START),cap_seconds=CAP,scope='128 GX study and assignment control packets, 32 paired groups each S0/S1, EN/FI balanced',delta='inverse(D_i) composed D_j; pre-emission; return iff Delta(r_j)=r_i',opportunities='lags 1..32 after strictly positive first ciphertext mismatch; clip to bodies',reader='physical read[pi[plaintext]] and context uses pi',uniform='F/83 same reader, (83-F)/(83*82) different',bank='independent product empirical post-opening full-body reader distributions',residual='indicator minus uniform; bank correction bank minus uniform and coupling indicator minus bank; accounting only',tests='per-level paired assignment minus study total residual; exact positive-sign binomial inclusive tail, ties removed, Holm 2 at .01; requires conditional sign exchangeability, assignments not randomized treatments',fixture=f,prior_exposure='Published control S2 and uniform medians in request and step239 note; no blindness claim.',pilot='Eight groups, 16 packets before freeze; included in main, no tuning.', preparation_correction='An earlier draft seal was invalid: comparator/failure-route rehearsal had not been completed. Interrupted incomplete output was quarantined without analysis. Corrected instrument and entire pilot precede this controlling freeze.')
 save(O/'PROTOCOL.json',protocol);save(O/'PROTOCOL.sha256',pin(O/'PROTOCOL.json'));clock('controlling freeze')
 rows=[]
 with (G/'opportunities.jsonl').open('w') as out:
  for i,x in enumerate(q):
   a,b=packet(x,True);rows.append(a)
   for z in b:out.write(json.dumps(dict(id=x['id'],trial=x['trial'],control=x['control'],language=x['language'],**z),separators=(',',':'))+'\n')
   if (i+1)%32==0: print('packets',i+1,flush=True)
 save(G/'packets.json',rows);save(O/'AGGREGATES.json',agg(rows));save(O/'TESTS.json',tests(rows));save(O/'SEALED.json',dict(files=[pin(G/'opportunities.jsonl'),pin(G/'packets.json'),pin(O/'AGGREGATES.json'),pin(O/'TESTS.json')],protocol=pin(O/'PROTOCOL.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));clock('closed outputs sealed')
if __name__=='__main__':main()
