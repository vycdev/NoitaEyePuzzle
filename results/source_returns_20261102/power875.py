"""Joint pilot bootstrap through the actual ordered decision rules."""
from common875 import *
from stage1_875 import stream
import decision875 as DEC
from scipy.stats import beta
import numpy as np
def run():
 clock('power_before');start=time.monotonic();rs=list(stream(G/'pilot/rows.jsonl'));groups={c:sorted([r for r in rs if r['cell']==c],key=lambda r:r['index']) for c in sorted({r['cell'] for r in rs})};assert all(len(g)==128 for g in groups.values())
 rng=np.random.default_rng(seed('whole-rule-power'));sf=DEC.source_flags();fresh,rev,selected=DEC.census();iterations=1000
 def draw(indices):
  out=[]
  for c,g in groups.items():
   n=1024 if c.startswith(('REAL__','RW__','RD__')) and not c.endswith('_NULL') else 512
   # All cells share the same trial-index resample, retaining measured pairing.
   for i,j in enumerate(indices[:n]):out.append(dict(cell=c,index=i,CMm5=g[j]['CMm5'],LATE5=g[j]['LATE5']))
  return out
 # Retain measured source/null/prose pairing in source qualification as well.
 source_groups={}
 prose=list(stream(G/'stage1/rows.jsonl'));prose={r['index']:r for r in prose if r['setting']=='PROSE'}
 for law,ident in selected.items():
  rrs=list(stream(G/'revision'/(ident+'.jsonl')))
  aa=sorted([r for r in rrs if r['setting']==ident and r['half']=='confirmation'],key=lambda r:r['index']);nn=sorted([r for r in rrs if r['setting']!=ident and r['half']=='confirmation'],key=lambda r:r['index'])
  source_groups[law]=np.array([[a['MAPW'],n['MAPW'],prose[a['index']]['MAPW']] for a,n in zip(aa,nn)],dtype=np.int8)
 def source_draw():
  mp=[];rm={}
  for law,ident in read(D/'FRAMES.json').items():
   z=fresh['groups'][ident];eligible=z['rejection']['eligible'];k=int(rng.binomial(2048,z['MAPW']/2048));mp.append(eligible and k>=205 and DEC.exact(k,0)<.002)
  for law,ident in selected.items():
   z=rev[ident];eligible=z['rejection']['eligible'];draw=source_groups[law][rng.integers(0,1024,1024)];k=int(draw[:,0].sum());w=int(((draw[:,0]==1)&(draw[:,1]==0)).sum());l=int(((draw[:,0]==0)&(draw[:,1]==1)).sum());pw=int(((draw[:,0]==1)&(draw[:,2]==0)).sum());pl=int(((draw[:,0]==0)&(draw[:,2]==1)).sum());rm[law]=eligible and k>=103 and DEC.exact(w,l)<.002 and DEC.exact(pw,pl)<.002;mp.append(rm[law])
  # NO_MAP uses all settings, whose observed rates are far from .05 in this run.
  return dict(map_part=any(mp),revision_map=rm,no_map=sf['no_map'])
 def winner_filter(rows):
  winners={l:max(['I_ARC','K0P'],key=lambda m:(sum(r['CMm5'] for r in rows if r['cell']==l+'__'+m),sum(r['LATE5'] for r in rows if r['cell']==l+'__'+m),m)) for l in ['RW','RD']}
  return [r for r in rows if not r['cell'].endswith('_NULL') or r['cell'].split('__')[1].removesuffix('_NULL')==winners[r['cell'].split('__')[0]]]
 # Planned-size point forecast, fixed before bootstrap and every main draw.
 point_indices=np.array([list(range(i%12,128,12))[(i//12)%len(range(i%12,128,12))] for i in range(1024)])
 point=draw(point_indices);point_anatomy=DEC.anatomy(point)['label'];point_label=DEC.verdict(winner_filter(point),dict(complete=True,powered=True,faults=[]),sf)
 counts=collections.Counter();asep=0;labelcounts=collections.Counter();anatomycounts=collections.Counter()
 for b in range(iterations):
  indices=np.empty(1024,dtype=np.int64)
  for phase in range(12):
   at=np.arange(phase,1024,12);pool=np.arange(phase,128,12);indices[at]=rng.choice(pool,len(at))
  rows=draw(indices);a=DEC.anatomy(rows)['label'];label=DEC.verdict(winner_filter(rows),dict(complete=True,powered=True,faults=[]),source_draw());counts[a+' / '+label]+=1;anatomycounts[a]+=1;labelcounts[label]+=1
  aa=[r for r in rows if r['cell']=='REAL__I_ARC'][:512];bb=[r for r in rows if r['cell']=='NONE__I_ARC'];w=sum(x['LATE5'] and not y['LATE5'] for x,y in zip(aa,bb));l=sum(y['LATE5'] and not x['LATE5'] for x,y in zip(aa,bb));asep+=DEC.exact(w,l)<.002
 def receipt(k):return dict(k=k,n=iterations,power=k/iterations,lower95=float(beta.ppf(.025,k,iterations-k+1)) if k else 0)
 checks=dict(real_vs_none=receipt(asep),anatomy_label=receipt(anatomycounts[point_anatomy]),revision_label=receipt(labelcounts[point_label]),joint_rule=receipt(counts[point_anatomy+' / '+point_label]))
 passed=all(z['lower95']>=.8 for z in checks.values())
 # Forecast runtime from real end-to-end pilot including both numerical workers.
 run=read(D/'PILOT_RUN.json');seconds=run['seconds'];tm=run['timings'];forecast_anatomy=tm['keys']*8;forecast_laws=tm['keys']*8;drops=[]
 for v in ['REAL','BIN','SHIFT','HALF','NONE']:
  scale=8 if v=='REAL' else 4;forecast_anatomy+=scale*(tm['source_'+v]+sum(tm['packet_'+v+'__'+m] for m in ['I_ARC','K0P']))
 for l in ['RW','RD']:forecast_laws+=8*(tm['source_'+l]+sum(tm['packet_'+l+'__'+m] for m in ['I_ARC','K0P']))+4*max(tm['null_'+l+'__'+m] for m in ['I_ARC','K0P'])
 forecast_anatomy*=1.1;forecast_laws*=1.1
 if forecast_anatomy>2700:forecast_anatomy-=1.1*4*tm['packet_HALF__K0P'];drops.append('K0P HALF')
 if forecast_anatomy>2700:forecast_anatomy-=1.1*4*tm['packet_SHIFT__K0P'];drops.append('K0P SHIFT')
 if forecast_anatomy>2700 or forecast_laws>2700:passed=False
 z=dict(pass_=passed,**{'pass':passed},iterations=iterations,point_anatomy=point_anatomy,point_label=point_label,checks=checks,labels=dict(labelcounts),anatomy_labels=dict(anatomycounts),joint_labels=dict(counts),forecast_seconds=dict(anatomy=forecast_anatomy,laws=forecast_laws),drop_cells=drops,interpretation='Conditional plug-in paired bootstrap from128 real pilot trials, joint event pairing and winner selection preserved; fixed source-frame/setting selection. Source qualification resampled from accepted confirmation counts; no uniform-power claim at arbitrary decision boundaries.',seconds=time.monotonic()-start)
 write(D/'POWER.json',z);checkpoint('power_complete',**z)
if __name__=='__main__':run()
