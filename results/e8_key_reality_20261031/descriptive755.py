import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare755 import *
def rate(v):
 n=len(v);k=int(sum(v));return dict(count=k,n=n,rate=k/n,exact95=A.interval(k,n),bits=-math.log2(k/n) if k else None,bits95=[-math.log2(x) if x else None for x in reversed(A.interval(k,n))])
def stage5():
 clock('stage5_before');rs=readrows(G/'rectangle_rows.jsonl');joint={};anatomy={}
 for l in ['all',*LANGS]:
  v=[r for r in rs if l=='all' or r['language']==l];joint[l]=rate([45<=r['S2']<=95 and r['E8']<=.227 for r in v]);groups={'low':[r for r in v if 45<=r['S2']<=95 and r['E8']<=.227],'rest':[r for r in v if not(45<=r['S2']<=95 and r['E8']<=.227)]};out={}
  for name,rows in groups.items():
   pairct=collections.Counter();runs=[];starts=[];lengths=[];pairshare=[];contrib=[];perpair=np.zeros(36)
   for r in rows:
    counts=[sum(g<=32 for g in p['lags']) for p in r['pairs']];den=sum(counts);pairshare.append(max(counts)/den if den else 0);contrib.append(sum(x>0 for x in counts));perpair+=counts
    for p,c in zip(r['pairs'],counts):
     pairct[f"{p['i']},{p['j']}"]+=c
     for start,length in p['runs']:
      if start<=32:lengths.append(min(length,33-start));starts.append(start)
    runs.append(sum(start<=32 for p in r['pairs'] for start,length in p['runs']))
   vals=np.array([r['S2'] for r in rows],float);pbar=float(vals.mean()/1152);ratio=float(vals.var(ddof=1)/(1152*pbar*(1-pbar))) if len(vals)>1 else None
   runfactor=sum(x*x for x in lengths)/sum(lengths) if lengths else None
   out[name]={'n':len(rows),'means':{f:float(np.mean([value(r,f) for r in rows])) for f in ['E8','S2',*BINS,'J',*FLOORS,'joint','C5']},'largest_pair_share_mean':float(np.mean(pairshare)),'contributing_pairs_mean':float(np.mean(contrib)),'return_runs_mean':float(np.mean(runs)),'run_length_mean':float(np.mean(lengths)) if lengths else None,'run_length_hist':dict(sorted(collections.Counter(lengths).items())),'run_start_lag_hist':dict(sorted(collections.Counter(starts).items())),'per_pair_count':dict(pairct),'per_pair_return_share':{p:c/sum(pairct.values()) for p,c in pairct.items()},'S2_variance_to_binomial':ratio,'compound_run_length_factor_E_L2_over_E_L':runfactor,'factor_caveat':'run-length-only compound Poisson approximation; pair/source/key dependence and fixed window alter dispersion'}
  diffs={f:out['low']['means'][f]-out['rest']['means'][f] for f in BINS};out['largest_absolute_bin_difference']=max(diffs,key=lambda f:abs(diffs[f]));out['bin_differences_low_minus_rest']=diffs;anatomy[l]=out
 save('DIRECT_JOINT.json',{'status':'LATE_DESCRIPTIVE','rates':joint,'saved751_K0':{'count':37,'n':1024},'interval_scope':'exact binomial reference for a crossed key/source panel; cells dependent, so not unconditional sampling coverage'});save('REALIZED_ANATOMY.json',{'status':'LATE_DESCRIPTIVE','exposed_posthoc':True,'groups':anatomy});clock('stage5_checkpoint');print(canon(joint),flush=True)
def stage6():
 clock('stage6_before');path=OLD/'generated/main/rows.jsonl';rs=readrows(path);out={}
 for arm in ['K0','K0_LOW','R_6_3']:
  out[arm]={}
  for l in ['all',*LANGS]:
   rows=[r for r in rs if r['id']==arm and not r['control'] and (l=='all' or r['language']==l)];out[arm][l]={}
   for name,pred in [('tail',lambda r:45<=r['S2']<=95 and r['E8']<=.227),('window',lambda r:45<=r['S2']<=95 and abs(r['E8']-.227)<=.03),('narrow',lambda r:56<=r['S2']<=76 and abs(r['E8']-.227)<=.03)]:
    for join in ['none','J>=90','J111+-20']:
     test=lambda r:pred(r) and (join=='none' or (r['J']>=90 if join=='J>=90' else abs(r['J']-111)<=20));out[arm][l][name+'/'+join]=rate([test(r) for r in rows])
 expected={'K0':[37,38,15],'K0_LOW':[22,28,13],'R_6_3':[494,148,64]};check={arm:[out[arm]['all'][name+'/none']['count'] for name in ['tail','window','narrow']] for arm in expected};save('STAGE6_BITS.json',{'status':'LATE_DESCRIPTIVE','rates':out,'owner_counts':expected,'recounts':check,'matches':check==expected,'interpretation':'Each row is an exposed posthoc joint event under that arm. Bits are -log2(rate); relative bits are separate arm-rate ratios, not a likelihood from a fitted model. A one-sided tail favors any arm with median below target, even if it overshoots past target.'})
 # This is the sole permitted Eye receipt read, exclusively inside Stage6.
 p=ROOT/'results/eye_return_ties_20261030/SITES.json';eye=json.loads(p.read_text());save('generated/stage6_eye_schema.json',{'type':type(eye).__name__,'keys':list(eye) if isinstance(eye,dict) else None,'receipt':eye})
 print('EYE_SCHEMA',canon(eye)[:12000],flush=True);clock('stage6_rates_checkpoint')
if __name__=='__main__':globals()['stage'+sys.argv[1]]()
