print('780_STAGE1_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
ARMS=['TWIN_ARC20','R_6_3_W2','K0_W1'];WINDOWS=[0,8,16,24,32]
def observations(pt,ct,block):
 out=[]
 for i,j,f in S.TREE:
  diff=[int(x!=y)for x,y in zip(pt[i],pt[j])];cs=np.cumsum([0]+diff).tolist()
  for g in range(1,65):
   t=f+g
   if t>=min(L[i],L[j]):break
   ds=[cs[t]-cs[max(f,t-w)]if w else cs[t]-cs[f]for w in WINDOWS]
   out.append([g,*ds,int(pt[i][t]==pt[j][t]),int(ct[i][t]==ct[j][t]),(block//2)%2,block,i,j,t])
 return out
def model_fit(v,feature,selection=None):
 a=np.asarray(v,dtype=np.int32);sel=np.ones(len(a),bool)if selection is None else selection(a);n=np.zeros((65,65),float);k=n.copy()
 np.add.at(n,(a[sel,0],a[sel,1+feature]),1);np.add.at(k,(a[sel,0],a[sel,1+feature]),a[sel,7])
 base=(k.sum(axis=1)+1)/(n.sum(axis=1)+2);p=(k+10*base[:,None])/(n+10);return p
def cv(v,lo,hi):
 a=np.asarray(v,dtype=np.int32);use=(a[:,6]==1)&(a[:,0]>=lo)&(a[:,0]<=hi);res={}
 for fi,w in enumerate(WINDOWS):
  losses=[];blockloss=[]
  for fold in [0,1]:
   p=model_fit(v,fi,lambda a:(a[:,6]==1)&(a[:,8]!=fold));sel=use&(a[:,8]==fold);x=a[sel];pp=np.clip(p[x[:,0],x[:,1+fi]],1e-8,1-1e-8);loss=-x[:,7]*np.log(pp)-(1-x[:,7])*np.log(1-pp);losses.extend(loss.tolist())
   for b in sorted(set(x[:,9].tolist())):blockloss.append(float(np.mean(loss[x[:,9]==b])))
  res['total'if w==0 else str(w)]=dict(n=len(losses),log_loss=float(np.mean(losses)),block_loss=desc(blockloss),method='two folds by (block//2)%2, each balanced EN/FI; train per-lag/count beta shrink10 to per-lag empirical mean; tied positions only')
 return res
def run():
 clock('stage1_before');native();rs=list(rows(SAVED/'rows.jsonl'));by=collections.defaultdict(list)
 for r in rs:by[r['id']].append(r)
 census={}
 for a,v in by.items():
  census[a]=dict(n=len(v),S2=desc([r['S2']for r in v]),raw_bins=[statistics.median(r['bins'][b]for r in v)for b in range(5)],E8=statistics.median(r['E8']for r in v),Omega=desc([r['Omega']for r in v if r['Omega']is not None]),largest=desc([r['largest']for r in v]),endpoints={f:ev([r[f]for r in v])for f in ['CM','CMm','CMm5','CM5F','MF','RUN5','LATE4','LCM']},LATE5=ev([45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24 for r in v]),CMm5_Omega=[r['Omega']for r in v if r['CMm5']])
 comp={}
 for a in ['TWIN_ARC20','R_6_3_W2']:
  comp[a]={}
  for b in ['R_6_3_W2','K0_W1','K0_F1']:
   aa={r['trial']:r for r in by[a]};bb={r['trial']:r for r in by[b]};ts=sorted(aa.keys()&bb.keys());comp[a][b]={f:ptest([aa[t][f]for t in ts],[bb[t][f]for t in ts])for f in ['LATE4','CMm','CMm5','LCM','MF']}
 save('SAVED_CENSUS.json',dict(role='DESCRIPTIVE',new_ciphers=0,cells=census,comparisons=comp))
 seen=collections.Counter();data={a:[]for a in ARMS};blocks={a:[]for a in ARMS};agg={a:collections.defaultdict(lambda:[0,0])for a in ARMS+['TWIN_ARC20_NULL']};nullparts=collections.Counter();null_lags=collections.Counter();nullpair=collections.Counter();current={};geometry={}
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id']
  if a in ARMS and seen[a]<256:
   b=seen[a];seen[a]+=1;obs=observations(q['pt'],q['S'],b);data[a].extend(obs);r=next(x for x in by[a]if x['trial']==q['trial']);z=extra780(dict(r),q['S']);blocks[a].append(dict(trial=q['trial'],index=q['index'],pt=q['pt'],**{f:z[f]for f in ['bins','lag','gaps64','gaps_total64','b','B15','T_b','F_early','F_late','slope']}));current[a]=q
   k=q['key'];support=set(k.get('geometry',{}).get('support_X',[])+k.get('geometry',{}).get('support_Y',[]));Cc=k['S'];powers=list(range(83));ex=[]
   for lag in range(1,65):
    powers=[Cc[x]for x in powers];bank=set(k['read']);ex.append(dict(lag=lag,visible_support=sorted({powers[x]for x in bank}&support),count=len({powers[x]for x in bank}&support)))
   geometry[a]=dict(bank=k['read'],support=sorted(support),drift_exposure=ex,scope='C-only transport can expose these support sites; actual swaps can reroute paths, so this is not a hard memory cutoff.')
   for o in obs:
    g,d,*_=o;tie=o[6];ret=o[7];bn=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;db='1-4'if d<=4 else'5-12'if d<=12 else'13+'
    for key in [(str(bn+1),db,str(tie)),('lag'+str(g),str(tie))]:agg[a][key][0]+=1;agg[a][key][1]+=ret
  elif a=='TWIN_ARC20_NULL'and seen[a]<256:
   parent=current.get('TWIN_ARC20')
   if not parent or parent['trial']!=q['trial']:continue
   seen[a]+=1;mask=[[False]*n for n in L]
   for h in H.hits(parent['S']):
    for t in range(h['start'],h['end']):mask[h['i']][t]=True;mask[h['j']][t+h['offset']]=True
   for o in observations(parent['pt'],q['S'],seen[a]-1):
    g,d=o[:2];tie=o[6];ret=o[7];i,j,t=o[10:];bn=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;db='1-4'if d<=4 else'5-12'if d<=12 else'13+'
    agg[a][str(bn+1),db,str(tie)][0]+=1;agg[a][str(bn+1),db,str(tie)][1]+=ret;null_lags[g]+=ret
    if g>=33:
     tag='both_protected'if mask[i][t]and mask[j][t]else'one_protected'if mask[i][t]or mask[j][t]else'neither_protected';nullparts[tag+'_opportunities']+=1;nullparts[tag+'_returns']+=ret;nullpair[i,j,g]+=ret
  if all(seen[a]>=256 for a in ARMS+['TWIN_ARC20_NULL']):break
  if sum(seen.values())and sum(seen.values())%256==0:clock('stage1_stream_progress',counts=dict(seen))
 assert all(seen[a]==256 for a in ARMS+['TWIN_ARC20_NULL'])
 kernels={a:{'/'.join(k):dict(n=v[0],returns=v[1],rate=v[1]/v[0],exact95=interval(v[1],v[0]))for k,v in sorted(ag.items())if v[0]}for a,ag in agg.items()}
 cvs={a:{'all_lags':cv(data[a],1,64),'late17_32':cv(data[a],17,32)}for a in ARMS};best=min(cvs['TWIN_ARC20']['late17_32'],key=lambda k:cvs['TWIN_ARC20']['late17_32'][k]['log_loss']);fi=0 if best=='total'else WINDOWS.index(int(best))
 save('SAVED_KERNEL.json',dict(role='DESCRIPTIVE',blocks=256,cells=kernels,cross_validation=cvs,selected_window=best,selection='minimum held-out tied-return log loss on17..32 among frozen total/8/16/24/32; report-only, frozen before new sources/ciphers',geometry=geometry))
 save('SAVED_FLATNESS_GAPS.json',dict(role='DESCRIPTIVE',cells={a:dict(n=256,scalar={f:desc([r[f]for r in blocks[a]])for f in ['b','T_b','F_early','F_late','slope','gaps_total64']},B15=ev([r['B15']for r in blocks[a]]),raw_by_lag={str(g):desc([r['lag'][g-1]for r in blocks[a]])for g in range(1,65)},gaps_by_gap={str(g):desc([r['gaps64'][g-2]for r in blocks[a]])for g in range(2,65)})for a in ARMS},Eye=dict(raw_total64=564,dedup_total64=552,b=110.904,Omega=60/132),Eye_unavailable='Individual gaps13..64 and F_early/F_late/slope are absent from the five authorized committed receipts; no raw Eye reconstruction.',definitions=dict(b='Pearson chi-square83 labels on each body after longest opening; divergence retained',B15='inclusive abs(b-110.904)<=15',T_b='absolute b displacement from110.904 (explicit step780 descriptive definition)',F_early='same Pearson statistic on first half of each opening-removed body',F_late='same on second half',slope='F_late minus F_early')))
 save('NULL_BIN5_ANATOMY.json',dict(n=256,raw_bin5_mean=sum(null_lags[g]for g in range(33,65))/256,by_lag={str(g):null_lags[g]/256 for g in range(1,65)},protection=dict(nullparts),pair_lag=[dict(i=i,j=j,lag=g,returns=n)for(i,j,g),n in sorted(nullpair.items())if n],chance=sum(sum(f+g<min(L[i],L[j])for i,j,f in S.TREE)for g in range(33,65))/83,conclusion='The own null preserves detected map positions through a common label permutation, per-body histograms and fixed prefixes. Protected equality survives; the rest is not uniform independent83. This channel-specific excess is not a universal machine floor.'))
 # Counterfactual equality projection: no cipher and no sampling, same saved text
 # overwritten by canonical representatives of the frozen SB3L equality classes.
 projections={};p=plan780('SB3L',3)
 for a in ['TWIN_ARC20','R_6_3_W2']:
  train=np.asarray(data[a],np.int32);rates={tie:model_fit(data[a],fi,lambda v:v[:,6]==tie)for tie in [0,1]};pred=[]
  for b in blocks[a]:
   flat=sum(b['pt'],[]);flat=[flat[p['groups'][p['ids'][x]][0]]for x in range(1027)];pt=[flat[o:o+n]for o,n in zip(OFF,L)];bins=[0.]*5
   for o in observations(pt,pt,0):
    g=o[0];bn=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;bins[bn]+=float(rates[o[6]][g,o[1+fi]])
   pred.append(bins)
  projections[a]=dict(n=256,mean_bins=np.mean(pred,axis=0).tolist(),mean_S2=float(np.mean(np.sum(np.asarray(pred)[:,:4],axis=1))),method='saved source canonical-class projection plus frozen per-lag/tie/recent-d kernel; no ciphertext; source prior approximate, histories explicitly changed, no uncertainty claim')
 save('PROJECTIONS_FROZEN.json',dict(before_any_fresh_draw=True,lead_arithmetic=dict(bins=[4,12,24,36,26],S2=76,assumptions='held rates and histories ignored; lead exposed posthoc arithmetic'),kernel=projections,TWS_proxy='same TW kernel before any slip data; no claim that changing bank preserves kernel',selected_window=best,plan_hash=digest(p)))
 save('kernel_data.json',{a:data[a]for a in ARMS},G)
 checkpoint('stage1',passed=True,new_cipher_draws=0,saved_rows=len(rs),kernel_blocks=dict(seen),selected_window=best)
if __name__=='__main__':run()
