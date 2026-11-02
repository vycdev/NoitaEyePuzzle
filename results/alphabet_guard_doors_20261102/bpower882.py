from aseal882 import *
from doors882 import *
def run():
 checkpoint('B_pilot_review_before');rs=load('pilot');summary=compact(rs);write(D/'PILOT_COMPACT.json',summary);ks=read(D/'KERNEL_SELECTION.json');choices={};forecasts={};selected=[]
 names=['NAT']+[a for a,q in ks['arms'].items()if q['status']=='SURVIVES']
 for a in names:
  w=max([2,3,4],key=lambda w:(sum(r['LATE5']for r in rs if r['id']==f'{a}_G0W{w}_SB3L'),sum(r['CMm5']for r in rs if r['id']==f'{a}_G0W{w}_SB3L'),-w));choices[a]=w
  for c in [f'{a}_G0W{w}',f'{a}_G3W3']:
   rates={t:sum(r['JOINT51']for r in rs if r['id']==c+'_'+t)/128 for t in TEXTS if any(r['id']==c+'_'+t for r in rs)};forecasts[c]=dict(rates=rates,main=max(rates.values(),default=0)>=.02)
   if forecasts[c]['main']and not all(q['status']=='NO_KERNEL'for q in ks['arms'].values()):selected.append(c)
 # Language-stratified paired whole-event tuples, same REF draw reused per replicate.
 rng=np.random.default_rng(882550000);reps=2000;labels=collections.Counter()
 if selected:
  cells=['REF_'+t for t in TEXTS]+[c+'_'+t+s for c in selected for t in TEXTS for s in ['', '_NULL']];arr={(a,l):np.array([[r['LATE5'],r['CMm5'],r['JOINT51']]for r in sorted(rs,key=lambda r:r['trial'])if r['id']==a and r['language']==l],dtype=np.int8)for a in cells for l in ['en','fi']}
  for key,v in arr.items():
   if len(v)==0:arr[key]=np.zeros((64,3),dtype=np.int8)
  for _ in range(reps):
   ix={l:rng.integers(0,64,512)for l in ['en','fi']};g={}
   for a in cells:
    nn=512 if a.endswith('_NULL')else 1024;v=np.empty((nn,3),dtype=np.int8)
    for parity,l in enumerate(['en','fi']):pool=arr[a,l];v[parity::2]=pool[ix[l][:nn//2]%len(pool)]
    g[a]=dict(n=nn,**{e:int(v[:,j].sum())for j,e in enumerate(['LATE5','CMm5','JOINT51'])})
   corners={}
   for c in selected:
    for t in TEXTS:
     a=c+'_'+t;x,y,z=[g[q]for q in [a,'REF_'+t,a+'_NULL']];xr=x['JOINT51']/1024;yr=y['JOINT51']/1024;ok=xr>=.02 and xr>=4*yr and two(x['JOINT51'],1024,y['JOINT51'],1024)<.002 and two(x['JOINT51'],1024,z['JOINT51'],512)<.002 and x['LATE5']>=.5*y['LATE5'];corners[a]=dict(passes=ok,arm='A'if c.startswith('ALPHA')else'G'if c.startswith('GUARD')else'NAT')
   labels[decideB(dict(groups=g,corners=corners),selected)]+=1
  power=sum(n for a,n in labels.items()if a.startswith('ESCAPE'))/reps
 else:power=None
 powered=power is None or power>=.8
 timings=[read(p)['seconds']for p in D.glob('PILOT_RUN*.json')];forecast=max(timings)*8*len(timings)/2*(2+4*len(selected))/(2+4*len(names)+2*len(names))*1.2 if timings else 0
 passed=powered and forecast<1200;write(D/'B_SELECTION.json',dict(choices=choices,forecasts=forecasts,selected=selected,pilot_only=True,rule='LATE5 then CMm5 then smallerw; whole measured JOINT51 rate >=.02 on any text; no main read'))
 write(D/'B_POWER.json',dict(passed=passed,powered=powered,power=power,replicates=reps if selected else 0,labels=dict(labels),main_forecast_s=forecast,scope='Paired whole-event-tuple language-stratified plug-in at measured pilot rates, exact two-sample Fisher final labels, own null512, shared REF1024. Unpiloted FSL windows2/4 are conservatively zero donors. No near-threshold power guarantee.'))
 write(D/'B_PRE_MAIN.json',dict(passed=passed,controls=read(D/'B_CONTROLS.json')['passed'],selection=selected,code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},protocol_sha256=sha(D/'PROTOCOL.json')))
 if not selected or not passed:
  z=primitivesB([],[]);z.update(label=decideB(z,[],powered=powered,complete=forecast<1200,kernel_status={a:q['status']for a,q in ks['arms'].items()}),main_ran=False,selected=selected,power=power);write(D/'VERDICT_B.json',z)
 checkpoint('B_pilot_review_complete',selected=selected,power=power,forecast=forecast,passed=passed)
if __name__=='__main__':run()
