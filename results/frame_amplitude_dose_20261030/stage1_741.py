from common741 import *
import numpy as np
import shutil
clock('stage1_anatomy_before')
src=ROOT/'results/cage_typical_key_20261030/generated/repaired_screen';oldrows=list(rows(src/'rows.jsonl'));pinfiles=[pin(src/x) for x in ('packets.jsonl','rows.jsonl','jobs.json')]
local=G/'saved739_packets.jsonl';shutil.copyfile(src/'packets.jsonl',local)
node('anatomy741.cjs',local,G/'saved_anatomy.jsonl',timeout=600)
rr=list(rows(G/'saved_anatomy.jsonl'));result={};rng=np.random.default_rng(741001000)
for a in ['K0','FRAME_PRODUCT_c32','FRAME_SUM_c32','SUFFIX_SHUTTER_c32']:
 aa=[r for r in rr if r['id']==a];assert len(aa)==64
 for r in aa:
  o=next(x for x in oldrows if x['id']==a and x['trial']==r['trial']);assert [sum(r['categories'][c][i] for c in r['categories']) for i in range(64)]==o['lag_counts']
 scopes={}
 for scope in ('all','en','fi'):
  v=[r for r in aa if scope=='all' or r['language']==scope];ns=len(v)
  h=np.array([[sum(sum(r['categories'][c][lo:hi]) for c in r['categories']) for lo,hi in BINS] for r in v]);opp=np.array([[sum(r['den'][lo:hi]) for lo,hi in BINS] for r in v]);ix=rng.integers(ns,size=(10000,ns));samples=h[ix].sum(axis=1)/opp[ix].sum(axis=1)/EYE
  cat={c:dict(S2=sum(sum(r['categories'][c][:32]) for r in v),bins=[sum(sum(r['categories'][c][lo:hi]) for r in v) for lo,hi in BINS]) for c in v[0]['categories']};total=sum(z['S2'] for z in cat.values())
  for z in cat.values():z['shareS2']=z['S2']/total
  scopes[scope]=dict(n=ns,S2_total=total,categories=cat,ratios=(h.sum(axis=0)/opp.sum(axis=0)/EYE).tolist(),ratio95=np.quantile(samples,[.025,.975],axis=0).T.tolist(),delimiter_share=qs([r['share'] for r in v]))
 quart=[]
 order=sorted(aa,key=lambda r:(r['share'],r['trial']))
 for ix in range(4):
  v=order[ix*16:(ix+1)*16];n=sum(sum(sum(r['categories'][c][:32]) for c in r['categories']) for r in v);pre=sum(sum(r['categories']['neither_closed'][:32]) for r in v);quart.append(dict(q=ix+1,n=16,share_range=[v[0]['share'],v[-1]['share']],S2=n,preclose_share=pre/n))
 result[a]=dict(scopes=scopes,delimiter_quartiles=quart)
save('ANATOMY.json',dict(status='PASS',new_blocks=0,source_files=pinfiles,definition='Before emission at d+lag: closes are updates at positions d through d+lag-1. pre-close means neither side closed. merged means entire 83-card deck equal. K0 index0 is a descriptive virtual delimiter, not an action boundary.',bootstrap='10000 whole-block draws per arm/scope, percentile95; exposed descriptive analysis',arms=result))
# Delimiter prediction removes saved pre-close returns invalidated by larger delimiter sets, adding accidental baseline for removed cells; rest retained.
p=[r for r in rr if r['id']=='FRAME_PRODUCT_c32'];pred={}
for a in ARMS:
 vals=[];es=[]
 for r in p:
  total=[sum(r['categories'][c][i] for c in r['categories']) for i in range(64)];pre=r['categories']['neither_closed'];rest=[total[i]-pre[i] for i in range(64)]
  if a.startswith('FRAME_PRODUCT'):
   m=a.split('_m')[1];m=str(27 if r['language']=='en' else 30) if m=='A' else m
   keep=r['survival'][m];x=[rest[i]+keep[i]+(pre[i]-keep[i])/83 for i in range(64)]
  else:
   k=int(a.split('_k')[1]);x=[rest[i]+pre[i]/k+(pre[i]-pre[i]/k)/83 for i in range(64)]
  s=sum(x[:32]);vals.append(s);es.append(sum(x[:8])/s)
 pred[a]=dict(medianS2=statistics.median(vals),medianE8=statistics.median(es),method='saved event thinning heuristic; remaining post-close returns retained; removed returns get1/83; no new source/key draws')
save('PREDICTIONS.json',pred);clock('stage1_anatomy_checkpoint')
print(json.dumps({a:result[a]['scopes']['all'] for a in result},indent=2))
