print('771_KERNEL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
BKT=[str(d)for d in range(9)]+['9-12','13-16','17-24','25+']
def engine():
 lib=C.CDLL(str(G/'kernel771.dylib'));lib.kernel771.argtypes=[C.c_void_p]*6+[C.c_int]*3+[C.c_void_p]*4;return lib
def count(q,lib=None):
 lib=lib or engine();out=np.zeros((13,5,2,2,2),np.int64);theory=np.zeros((13,5,2,2),np.float64);k=q['key'];tree=R.ints(sum([list(x)for x in S.TREE],[]));block=R.ints(O.BLOCK)
 lib.kernel771(R.ints(sum(q['pt'],[])),R.ints(sum(q['S'],[])),R.ints(k['deck']),R.ints(k['read']),R.ints(sum(k['actions'],[])),R.ints(k['S']),len(k['read']),k['d'],1 if k['kind']=='RAIL'else 2 if k['kind']=='IRREG'else 0,tree,block,out.ctypes.data,theory.ctypes.data)
 return out,theory
def summarize(a,t):
 rows=[]
 for d,b,br,e in itertools.product(range(13),range(5),range(2),range(2)):
  n,k=map(int,a[d,b,br,e]);
  if n:rows.append(dict(d=BKT[d],lag_bin=b+1,branch=['same','cross'][br],tied=bool(e),n=n,returns=k,rate=k/n,exact95=D.interval(k,n),reader_miss_theory=float(t[d,b,br,e]/n)))
 pooled={}
 for e in range(2):
  v=a[:,:,:,e].sum(axis=(1,2));tt=t[:,:,:,e].sum(axis=(1,2));pooled['tied'if e else'unequal']={BKT[d]:dict(n=int(n),returns=int(k),rate=float(k/n)if n else None,exact95=D.interval(int(k),int(n))if n else[0,1],reader_miss_theory=float(tt[d]/n)if n else None)for d,(n,k)in enumerate(v)}
 spreads=[]
 for d in range(1,9):
  v=a[d,:,:,1].sum(axis=1);rates=[(b+1,float(k/n),int(n))for b,(n,k)in enumerate(v)if n>=200]
  if len(rates)>=2:spreads.append(dict(d=d,spread=max(r for b,r,n in rates)-min(r for b,r,n in rates),bins=rates))
 return dict(rows=rows,pooled=pooled,lag_spreads=spreads,label='KERNEL_D'if all(v['spread']<=.03 for v in spreads)else'KERNEL_LAG')
def prediction(pt,rates):
 bins=[0.]*5;var=[0.]*5;ties=[0]*5;diff=[0]*5
 for i,j,f in S.TREE:
  d=0
  for t in range(f,min(L[i],L[j])):
   lag=t-f
   if 1<=lag<=64:
    b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;e=pt[i][t]==pt[j][t];v=rates['tied'if e else'unequal'].get(kernel_bucket(d));p=v['rate']if v and v['rate']is not None else 1/83;bins[b]+=p;var[b]+=p*(1-p);ties[b]+=e;diff[b]+=not e
   d+=pt[i][t]!=pt[j][t]
 return dict(bins=bins,S2=sum(bins[:4]),variance=var,ties=ties,differences=diff)
def run():
 clock('stage1_before');lib=engine();agg={};blocks=[];counts=collections.Counter();theory_before={}
 # Arithmetic prediction recorded before empirical counting. True history, randomized reader,
 # empirical source letter weights; no independent-position covariance assumption here.
 save('THEORY_PRECOUNT.json',dict(status='DONE',formula='sum_a pi_text(a) 1[D_i(t)[reader_i(a)] = D_j(t)[reader_j(a)]]. Decks advanced through every actual previous source letter, including the three-letter R63 delayed queue.',K0_heuristic='.675^d is an exposed owner approximation, not imposed on counts',expectation='K0 loses agreement quickly with differing letters; delayed R63 may be nonmonotone in d and retain lag dependence.',limits='This is the exact random-next-reader arithmetic on saved actual histories. It does not assert iid differing letters or reader independence across positions.'))
 streams=[('763',ROOT/'results/branch_key_card_20261031/generated/main/packets.jsonl',{'K0':1024,'K0_BRANCH':1024,'R_6_3':1024}),('767',OLD/'generated/frontier/packets.jsonl',None),('766',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl'),{'TWIN41':256})]
 statuses={}
 for origin,path,limits in streams:
  if not path.exists():statuses[origin]='LATE_DESCRIPTIVE: saved packet stream missing';continue
  seen=collections.Counter()
  for q in stream(path):
   if q.get('control'):continue
   arm=q.get('id',q.get('machine'));machine=q.get('machine',arm.split('__')[-1]);law=arm.split('__')[0]if'__'in arm else'W2'
   if origin=='763'and arm not in limits:continue
   if origin=='766':
    if 'TWIN41'not in arm or q.get('w',2)!=2:continue
    machine='TWIN41';arm='TWIN41'
   if limits and seen[arm]>=limits.get(arm,0):continue
   if origin=='767'and machine not in ['K0','R_6_3']:continue
   key=origin+'/'+machine+'/'+law;seen[arm]+=1;counts[key]+=1
   if 'actions'in q['key']:a,t=count(q,lib)
   else:
    a=np.zeros((13,5,2,2,2),np.int64);t=np.zeros((13,5,2,2),np.float64)
    for db,b,br,e,ret,*rest in observations(q):
     ix=(BKT.index(db),b,int(br=='cross'),int(e));a[ix+(0,)]+=1;a[ix+(1,)]+=ret
   if key not in agg:agg[key]=[np.zeros_like(a),np.zeros_like(t)]
   agg[key][0]+=a;agg[key][1]+=t
   if origin=='763':
    g='763/'+machine+'/ALL'
    if g not in agg:agg[g]=[np.zeros_like(a),np.zeros_like(t)]
    agg[g][0]+=a;agg[g][1]+=t
   if origin=='767':blocks.append(dict(trial=q['trial'],id=arm,source_hash=q['source_hash'],pt=q['pt'],bins=R.returns(q['S'])['bins'],S2=R.returns(q['S'])['S2']))
   if sum(seen.values())%512==0:clock('stage1_progress',origin=origin,blocks=sum(seen.values()))
   if limits and all(seen[a]>=n for a,n in limits.items()):break
  statuses[origin]=dict(status='DONE',counts=dict(seen))
 summary={key:summarize(*v)for key,v in sorted(agg.items())}
 for key,v in summary.items():
  if 'K0_BRANCH'in key:
   for x in v['rows']:x['reader_miss_theory']=None
   for g in v['pooled'].values():
    for x in g.values():x['reader_miss_theory']=None
   v['theory_status']='LATE_DESCRIPTIVE_UNAVAILABLE: branch-dependent action tables do not have a single shared-action native reader model'
 save('KERNEL_TABLES.json',dict(status='DONE',streams=statuses,counts=dict(counts),groups=summary))
 save('kernel_counts.json',{k:dict(counts=v[0].tolist(),theory=v[1].tolist())for k,v in agg.items()},G)
 hold={};predrows=[]
 for q in blocks:
  machine=q['id'].split('__')[-1];rates=summary['763/'+machine+'/ALL']['pooled'];p=prediction(q['pt'],rates);predrows.append(dict(trial=q['trial'],id=q['id'],actual_bins=q['bins'],actual_S2=q['S2'],**p))
 for cell in sorted({x['id']for x in predrows}):
  v=[x for x in predrows if x['id']==cell];mb=[statistics.median(x['bins'][b]for x in v)for b in range(5)];ab=[statistics.median(x['actual_bins'][b]for x in v)for b in range(5)];rho=float(spearmanr([x['S2']for x in v],[x['actual_S2']for x in v]).statistic);rho=None if not math.isfinite(rho)else rho
  margins=[max(2,.2*abs(a))-abs(p-a)for p,a in zip(mb,ab)];hold[cell]=dict(n=len(v),predicted_median_bins=mb,actual_median_bins=ab,bin_margins=margins,Spearman=rho,Spearman_margin=None if rho is None else rho-.5,label='KERNEL_OK'if min(margins)>=0 and rho is not None and rho>=.5 else'KERNEL_WEAK')
 ratios={d:summary['763/K0/ALL']['pooled']['tied'][d]['rate']/summary['763/R_6_3/ALL']['pooled']['tied'][d]['rate']for d in BKT if summary['763/R_6_3/ALL']['pooled']['tied'][d]['rate']}
 residual_SD={m:[float(np.std([x['actual_bins'][b]-x['bins'][b]for x in predrows if x['id'].endswith('__'+m)],ddof=1))for b in range(5)]for m in ['K0','R_6_3']}
 save('HOLDOUT.json',dict(status='DONE',fit='763 only, first1024 originals per machine',holdout=hold,ratio_K0_over_R63=ratios,residual_SD=residual_SD,later_predictions_report_only=any(x['label']=='KERNEL_WEAK'for x in hold.values()),chance='Unequal source positions use the empirical unequal rate at d; tied source positions use fitted r(d). No ciphertext or actual return enters a block prediction.'))
 save('holdout_predictions.jsonl',predrows,G);checkpoint(1,status='DONE',kernel_labels={m:summary['763/'+m+'/ALL']['label']for m in ['K0','K0_BRANCH','R_6_3']},holdout_labels={k:v['label']for k,v in hold.items()})
