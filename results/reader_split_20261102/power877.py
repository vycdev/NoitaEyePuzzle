from common877 import *
from pipeline877 import *
import numpy as np
from scipy.stats import fisher_exact

def rows(stage):return[r for slot in [0,1]for r in lines(G/stage/('part'+str(slot))/'rows.jsonl')]
def fromarrays(cells):
 g={a:dict(n=len(v),LATE5=int(v[:,0].sum()),CMm5=int(v[:,1].sum()))for a,v in cells.items()if not a.endswith('_NULL')};pairs={}
 for text in TEXTS:
  for cell in CELLS:
   a=cell+'_'+text
   for b in ['000_'+text,a+'_NULL']:
    if b not in cells:continue
    n=min(len(cells[a]),len(cells[b]));x=cells[a][:n,0]>0;y=cells[b][:n,0]>0;w=int((x&~y).sum());l=int((y&~x).sum());pairs[a+':'+b]=dict(n=n,wins=w,losses=l,p=tail(w,l))
 return dict(groups=g,pairs=pairs)

def run():
 checkpoint('pilot_review_before');rs=rows('pilot');reps=2000;hist=read(ROOT/'results/k0_arc_bridge_20261102/MAIN_COMPACT.json')['groups'];agree={}
 for c,rname in [('000','FIXED'),('111','IRREG')]:
  for t in TEXTS:
   arm=c+'_'+t;v=[r for r in rs if r['id']==arm];h=hist['K0P_D3_'+rname+'_'+t+'/all']['events']
   for e in ['LATE5','CMm5']:
    a=sum(r[e]for r in v);b=h[e]['k'];m=h[e]['n'];p=float(fisher_exact([[a,len(v)-a],[b,m-b]]).pvalue);agree[arm+':'+e]=dict(current=[a,len(v)],historical=[b,m],p=p)
 write(D/'ANCHOR_AGREEMENT.json',agree)
 assert all(x['p']>.002 for x in agree.values()),'870 anchor mismatch; diagnose before main'
 times=[read(D/('PILOT_RUN'+str(s)+'.json'))['seconds']for s in [0,1]];forecast=max(times)*8*1.2;reports=REPORT[:];cuts=[]
 # Measured per-arm time is approximated by equal allocation only for forecast cuts.
 while forecast>2700 and reports:
  x=reports.pop(0);cuts.append(x);forecast*= (17+len(reports))/(18+len(reports))
 n=1024
 if forecast>2700:n=768;cuts.append('all factor cells reduced to768');forecast*=.75
 nn=512
 arms=PRIMARY+REPORT
 arr={a:{lang:np.array([[bool(r['LATE5']),bool(r['CMm5'])]for r in sorted(rs,key=lambda x:x['trial'])if r['id']==a and r['language']==lang],dtype=np.int8)for lang in ['en','fi']}for a in arms+[a+'_NULL'for a in arms]}
 ordered={a:np.array([[r['LATE5'],r['CMm5']]for r in sorted(rs,key=lambda x:x['trial'])if r['id']==a],dtype=np.int8)for a in arr}
 p=primitives(rs);q=fromarrays(ordered)
 assert all(p['groups'][a]==q['groups'][a]for a in p['groups'])
 assert p['pairs']==q['pairs'],'array/production primitives mismatch'
 rng=np.random.default_rng(877500000);out={}
 for alt in ['NAMING_SUFFICES','FRAME_NEEDED']:
  labels=collections.Counter()
  for _ in range(reps):
   cells={a:np.empty((nn if a.endswith('_NULL')else n,2),dtype=np.int8)for a in arr}
   for parity,lang in enumerate(['en','fi']):
    ix=rng.integers(0,64,n//2)
    for a in arms:cells[a][parity::2]=arr[a][lang][ix]
    for a in arms:
     ni=rng.integers(0,32,nn//2);cells[a+'_NULL'][parity::2]=arr[a+'_NULL'][lang][ni]
    for t in TEXTS:
     donor=('111'if alt=='NAMING_SUFFICES'else'000')+'_'+t
     cells['001_'+t][parity::2]=arr[donor][lang][ix]
     cells['101_'+t][parity::2]=arr['000_'+t][lang][ix]
   labels[decide(fromarrays(cells))]+=1
  k=labels[alt];out[alt]=dict(replicates=reps,labels=dict(labels),power=k/reps,passes=k/reps>=.8)
 passed=all(v['passes']for v in out.values())and forecast<=2700
 write(D/'POWER.json',dict(passed=passed,alternatives=out,n=n,forecast_seconds=forecast,interpretation='Stratified measured paired empirical tuples;001 takes111 for naming alternative or000 for frame alternative;101 takes000. Actual whole-rule null tests and exact ratios/label order retained. Conditional plug-in alternatives, not measured-label prediction or uniform boundary power.'))
 write(D/'ALLOCATION.json',dict(n=n,null_n=nn,reports=reports,cuts=cuts,forecast_seconds=forecast,anchor_n=1024))
 write(D/'PRE_MAIN.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},protocol=sha(D/'PROTOCOL.json'),routes=read(D/'ROUTES.json'),powered=passed))
 checkpoint('pilot_complete',powered=passed,power=out,forecast_seconds=forecast,cuts=cuts)
if __name__=='__main__':run()
