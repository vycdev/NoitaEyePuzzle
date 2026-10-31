from common755 import *
def paired_stats(mats,seed=755940000,reps=999,perms=10000):
 rng=np.random.default_rng(seed);points=[];ses=[];meds=[];medses=[];details={};perm=np.zeros(perms)
 for l in LANGS:
  sel,ctl=[np.asarray(a,float) for a in mats[l]];assert sel.shape==ctl.shape and np.isfinite(sel).all() and np.isfinite(ctl).all();s,n=sel.shape
  x=sel.mean(0);y=ctl.mean(0);d=float(y.mean()-x.mean());med=float(np.median(ctl-sel));ix=rng.integers(0,n,(reps,n));iy=rng.integers(0,n,(reps,n));bs=y[iy].mean(1)-x[ix].mean(1);bm=np.median(ctl[:,iy]-sel[:,ix],axis=(0,2));js=np.array([np.delete(ctl-sel,i,axis=0).mean() for i in range(s)]);jm=np.array([np.median(np.delete(ctl-sel,i,axis=0)) for i in range(s)]);se=math.hypot(float(bs.std(ddof=1)),math.sqrt((s-1)/s*sum((js-js.mean())**2)));mse=math.hypot(float(bm.std(ddof=1)),math.sqrt((s-1)/s*sum((jm-jm.mean())**2)))
  vals=np.r_[x,y];orders=np.argsort(rng.random((perms,2*n)),axis=1);v=vals[orders];perm+=(v[:,n:].mean(1)-v[:,:n].mean(1))/2
  points.append(d);ses.append(se);meds.append(med);medses.append(mse);details[l]={'selected_mean':float(x.mean()),'control_mean':float(y.mean()),'shift':d,'shift95':[d-1.95996398454*se,d+1.95996398454*se],'paired_block_median':med,'paired_block_median95':[med-1.95996398454*mse,med+1.95996398454*mse]}
 d=sum(points)/2;se=math.sqrt(sum(v*v for v in ses))/2;m=sum(meds)/2;mse=math.sqrt(sum(v*v for v in medses))/2;gt=int(sum(perm>d+1e-12));eq=int(sum(abs(perm-d)<=1e-12));p=(gt+.5*eq)/perms
 return {'shift':d,'shift95':[d-1.95996398454*se,d+1.95996398454*se],'median':m,'median95':[m-1.95996398454*mse,m+1.95996398454*mse],'p':p,'permutation':{'reps':perms,'greater':gt,'ties':eq,'mid_p':True,'unit':'whole keys within each language'},'languages':details,'interval':'whole-key bootstrap SE plus delete-one-source jackknife SE in quadrature; normal95; no source replacement'}
def exact_key_c5(mats):
 # Exact conditional randomization over whole key labels, stratified by language.
 distributions=[];obs=0;denom=1
 for l in LANGS:
  a,b=mats[l];n=a.shape[1];assert a.shape==b.shape;values=list(map(int,np.r_[a.sum(0),b.sum(0)]));obs+=int(a.sum());denom*=math.comb(2*n,n);dp=[{} for _ in range(n+1)];dp[0]={0:1}
  for t,v in enumerate(values):
   for j in range(min(n,t+1),0,-1):
    for total,c in list(dp[j-1].items()):dp[j][total+v]=dp[j].get(total+v,0)+c
  assert sum(dp[n].values())==math.comb(2*n,n);distributions.append(dp[n])
 nums=collections.Counter()
 for a,ca in distributions[0].items():
  for b,cb in distributions[1].items():nums[a+b]+=ca*cb
 tail=sum(c for v,c in nums.items() if v>=obs);return dict(p=tail/denom,observed_selected_C5=obs,tail_numerator=str(tail),denominator=str(denom),method='exact whole-key label randomization within language; selected total inclusive upper tail')
def corner_result(mats):
 ex=exact_key_c5(mats);sel=sum(a.sum() for a,b in mats.values());ctl=sum(b.sum() for a,b in mats.values());ratio=float(sel/ctl) if ctl else None;yes=ex['p']<.01 and sel>=1.5*ctl and sel>ctl
 return {'label':'CORNER_KEYED' if yes else 'CORNER_NOT_SHOWN','selected_C5':int(sel),'control_C5':int(ctl),'ratio':ratio,'exact':ex}
