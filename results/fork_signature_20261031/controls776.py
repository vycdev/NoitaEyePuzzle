print('776_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
from scipy.stats import binomtest
clock('stage2_controls_start');protocol=load(P/'PROTOCOL.json');bb=books();save('book_arrays.npz',{},G)if False else None
keysets={m:list(rows(G/(m+'_control_keys.jsonl')))for m in PRIMARY+REPORT}
for q in keysets['TWIN41']:q['key']=oddkey(q['key'],q['trial'])
phys={};rng=np.random.default_rng(776020100)
for m,kk in keysets.items():
 clock('codec_controls_before',machine=m);n759=0;chars=0
 for j in range(10000):
  q=kk[j%40];n=Native(q['key']);book=bb[q['book_index']];at=int(rng.integers(0,len(book['tokens'])-50));pt=book['tokens'][at:at+49].tolist();ct=n.encode(pt);assert ct==inverse(n,pt),(m,j,'inverse');chars+=len(pt)
  if n.kind<=1:
   # 759 has no guard substitution. Under the frozen structural laws it must be redundant in these supported arms.
   assert ct==n.reference759(pt),(m,j,'codec759');n759+=1
 phys[m]=dict(full_encryptions=10000,characters=chars,codec759_comparisons=n759,inverse_comparisons=10000)
# Every one of 10,000 complete strings is rescanned independently, with complete prefix counts.
scanner={}
for m in PRIMARY:
 clock('scanner_controls_before',machine=m);q=keysets[m][0];n=Native(q['key']);b=bb[q['book_index']];v=[]
 for mi,mask in enumerate(protocol['masks']):
  S=[mask['fork'],32]if mi==0 else[mask['fork']];seed=776021100+mi;got,hits,hh=n.census(b,mask,[S],seed,10000,10000);counts=np.zeros(got.shape,np.uint64);checkhits=0
  for j in range(10000):
   at,a,c=replay_source(b,mask,S,seed,j);ca=n.encode(a);cc=n.encode(c);hit,prefix,observed=scan(ca,cc,mask);counts[0]+=np.array(prefix,np.uint64);checkhits+=hit
  assert np.array_equal(got,counts)and checkhits==hits,(m,mi,got.tolist(),counts.tolist());v.append(dict(mask=mi+1,strings=10000,hits=hits,prefix=got.tolist(),source_seed=seed))
 scanner[m]=v
# Reproduce saved d=1 conditional lag rates with the new simulator; these are control packets, not a new source-law estimate.
lag=collections.defaultdict(lambda:np.zeros((8,2),np.int64));seen=collections.Counter()
for q in rows(ROOT/'results/branch_key_card_20261031/generated/main/packets.jsonl'):
 m=q.get('machine',q['id'])
 if q.get('control')or m not in ['K0','R_6_3']or seen[m]>=1024:continue
 seen[m]+=1;n=Native(q['key']);ct=[n.encode(p)for p in q['pt']];assert ct==q['S']
 for i,j in itertools.combinations(range(9),2):
  a,b=q['pt'][i],q['pt'][j];f=next(t for t,(x,y)in enumerate(zip(a,b))if x!=y);d=0
  for t in range(f,min(f+9,len(a),len(b))):
   l=t-f
   if l>=1 and d==1 and a[t]==b[t]:lag[m][l-1,0]+=1;lag[m][l-1,1]+=ct[i][t]==ct[j][t]
   d+=a[t]!=b[t]
 if seen['K0']==seen['R_6_3']==1024:break
expected={'K0':[.684,.668,.644,.667,.662,.641,.662,.669],'R_6_3':[0,0,0,.695,.730,.715,.744,.716]};delay={}
for m,c in lag.items():
 rates=(c[:,1]/c[:,0]).tolist();assert max(abs(x-y)for x,y in zip(rates,expected[m]))<.03,(m,rates)
 if m=='R_6_3':assert sum(c[:3,1])==0
 delay[m]=dict(n=c[:,0].tolist(),returns=c[:,1].tolist(),rates=rates,expected=expected[m])
# Exact finite toy enumeration with 64 independently drawn legal keys, each delay; no fitted parameters.
toy=[];rr=np.random.default_rng(776022100)
for d in [0,3]:
 totalp=0.;sim=0;ntr=0;exactcounts=[];outcomes=[];targets=[]
 for ki in range(64):
  N=7;A=3;F=[0,2,4];Y=[1,3,5,6];S=[(x+1)%N for x in range(N)];actions=[]
  for a in range(A):
   z=list(range(N))
   for pool in[F,Y]:
    order=rr.permutation(pool).tolist()
    for j in range(0,len(order)-1,2):x,y=order[j:j+2];z[x],z[y]=z[y],z[x]
   actions.append([S[x]for x in z])
  k=dict(kind='RAIL',d=d,deck=rr.permutation(N).tolist(),read=F,actions=actions,S=S,guard=False,spare=6);n=Native(k);out=[]
  for a in range(3):
   for b in range(3):
    if a==b:continue
    for tail in itertools.product(range(3),repeat=4):
     x=[a,*tail];y=[b,*tail];cx=inverse(n,x);cy=inverse(n,y);assert cx==n.encode(x)and cy==n.encode(y);out.append(''.join('='if u==v else'!'for u,v in zip(cx,cy)))
  target=out[(ki*7)%len(out)];outcomes.append(out);targets.append(target);p=out.count(target)/len(out);exactcounts.append([out.count(target),len(out)]);sample=rr.integers(0,len(out),1024);c=sum(out[int(j)]==target for j in sample);sim+=c;totalp+=1024*p;ntr+=1024
 # Non-identical cell probabilities: exact Poisson-binomial distribution of sum using FFT polynomial powers is unnecessary; pool a random key each draw to get a genuine binomial.
 probs=[]
 for ki,(h,t)in enumerate(exactcounts):probs.append(h/t)
 p=sum(probs)/64;chosen=rr.integers(0,64,65536);sim=sum(outcomes[int(ki)][int(j)]==targets[int(ki)]for ki,j in zip(chosen,rr.integers(0,486,len(chosen))));pv=float(binomtest(int(sim),len(chosen),p).pvalue);assert pv>.001
 toy.append(dict(N=7,A=3,delay=d,keys=64,enumerated_pairs_per_key=486,expected_rate=p,trials=len(chosen),hits=int(sim),pooled_binomial_p=pv,exact_key_counts=exactcounts))
# A deterministic two-symbol planted string lets every segment mutant be tested with probability one versus zero.
mutants=[];q=keysets['R_6_3'][0];k=copy.deepcopy(q['key']);k['read']=k['read'][:2];k['actions']=k['actions'][:2];n=Native(k);b=dict(alphabet='AB',tokens=I([0]*1000),freq=I([1]*16));S=[24,32];left=[0]*49;right=left[:]
for t in S:right[t]=1
ca=n.encode(left);cb=n.encode(right);target=''.join('='if a==b else'!'for a,b in zip(ca[24:],cb[24:]));runs=[]
for ch,g in itertools.groupby(enumerate(target),lambda x:x[1]):
 v=list(g);runs.append(dict(equal=ch=='=',start=24+v[0][0],end=24+v[-1][0],length=len(v)))
mask=dict(fork=24,end=48,mask=target,runs=runs);g,h,_=n.census(b,mask,[S],776023100,512);assert h==512
for seg in runs:
 t=seg['start'];mm=copy.deepcopy(mask);s=list(target);s[t-24]='!'if s[t-24]=='='else'=';mm['mask']=''.join(s);g,h,_=n.census(b,mm,[S],776023100,512);assert h==0;mutants.append(dict(clock=t,mutant=mm['mask'],hits=h,trials=512))
save('CODEC_CONTROLS.json',dict(status='PASS',machines=phys,unsupported759='LF4 and TWIN41 require the separately written inverse-card codec because759 has no LF4/odd-orbit reader branch; all10000 match this reference. QT guard substitution is tested against759 where redundant.'))
save('SCANNER_CONTROLS.json',dict(status='PASS',machines=scanner));save('DELAY_CONTROLS.json',dict(status='PASS',saved_packet_counts=dict(seen),machines=delay));save('TOY_CONTROLS.json',dict(status='PASS',cells=toy));save('MASK_MUTANTS.json',dict(status='PASS',original_hits=512,trials=512,mutants=mutants))
save('STAGE2_CONTROLS_CHECKPOINT.json',dict(status='DONE',clock=clock('stage2_controls_checkpoint')))
