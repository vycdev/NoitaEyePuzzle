from pipeline879 import *
import numpy as np
from scipy.stats import fisher_exact

def load(stage):return[r for p in sorted((G/stage).glob('part*/rows.jsonl'))for r in lines(p)]
def arrayz(cells,part,sel):
 g={a:dict(n=len(v),**{e:int(v[:,j].sum())for j,e in enumerate(['LATE5','CMm5','JOINT51'])})for a,v in cells.items()};pairs={}
 targets=[c+'_'+t for c in ACELLS if c.endswith('K1')for t in TEXTS]if part=='A'else[c+'_'+t for c in sel for t in TEXTS]
 for a in targets:
  for b in [a+'_NULL',a.replace('K1','K0')if part=='A'else'G3W3_'+a.rsplit('_',1)[1]]:
   if b not in cells:continue
   for j,event in [(0,'LATE5'),(2,'JOINT51')]:
    n=min(len(cells[a]),len(cells[b]));x=cells[a][:n,j]>0;y=cells[b][:n,j]>0;w=int((x&~y).sum());l=int((y&~x).sum());pairs[a+':'+b+':'+event]=dict(n=n,wins=w,losses=l,p=exact(w,l))
 return dict(groups=g,pairs=pairs)

def run():
 checkpoint('pilot_review_before');tic=time.monotonic();aa=load('pilotA');bb=load('pilotB');reps=2000
 hist=read(ROOT/'results/reader_split_20261102/MAIN_COMPACT.json');agree={}
 for F in [0,1]:
  for R,N,old in [('K',0,'100'if F==0 else'110'),('W',1,'101'if F==0 else'111')]:
   for t in TEXTS:
    a=f'A{F}{R}{N}_'+t;v=[r for r in aa if r['id']==a];h=hist[old+'_'+t+'/all']['events']
    for e in ['LATE5','CMm5']:
     k=sum(r[e]for r in v);j=h[e]['k'];m=h[e]['n'];p=float(fisher_exact([[k,len(v)-k],[j,m-j]]).pvalue);agree[a+':'+e]=dict(current=[k,len(v)],old=[j,m],p=p)
 write(D/'ANCHOR_AGREEMENT.json',agree);assert all(z['p']>.002 for z in agree.values()),'877 anchor mismatch: diagnose before main'
 reach={c:sum(45<=r['S2']<=95 and r['bins'][0]<=6 for r in bb if r['id']==c+'_SB3L')/64 for c in GRID if int(c[1])<=2 and int(c[3])>=1};reachable=any(v>=.1 for v in reach.values())
 sel=select([dict(r,stage='grid')for r in bb if r['id'].split('_')[0]in GRID and not r['control']])
 rng=np.random.default_rng(879500000);powers={}
 def arr(rows,a,lang):return np.array([[bool(r[e])for e in ['LATE5','CMm5','JOINT51']]for r in sorted(rows,key=lambda r:r['trial'])if r['id']==a and r['language']==lang],dtype=np.int8)
 # Measured whole tuples, stratified by language and paired within source draw.
 aaarr={(a,l):arr(aa,a,l)for a in sorted(set(r['id']for r in aa))for l in ['en','fi']}
 bbarr={(a,l):arr(bb,a,l)for a in sorted(set(r['id']for r in bb))for l in ['en','fi']}
 for part,alternatives in [('A',['K_SUFFICES','W_NEEDED']),('B',['ESCAPES','DELAY_NEEDED'])]:
  for alt in alternatives:
   labels=collections.Counter()
   for _ in range(reps):
    cs={}
    def fill(a,donors,nn=1024):
     v=np.empty((nn,3),dtype=np.int8)
     for parity,l in enumerate(['en','fi']):
      pool=donors[l];ix=indices[l][:nn//2]%len(pool);v[parity::2]=pool[ix]
     cs[a]=v
    indices={l:rng.integers(0,64,512)for l in ['en','fi']}
    if part=='A':
     for F in [0,1]:
      for t in TEXTS:
       high=f'A{F}W1_'+t;low=f'A{F}K0_'+t
       for c in [f'A{F}K0',f'A{F}K1',f'A{F}W0',f'A{F}W1']:
        donor=high if c.endswith('W1')or(c.endswith('K1')and alt=='K_SUFFICES')else low
        fill(c+'_'+t,{l:aaarr[donor,l]for l in ['en','fi']})
       a=f'A{F}K1_'+t;fill(a+'_NULL',{l:aaarr[a+'_NULL',l]for l in ['en','fi']},512)
    else:
     for t in TEXTS:
      for c in sel+['G3W3']:
       high=c=='G3W3'or(c==sel[0]and alt=='ESCAPES')
       donors={l:(bbarr['G3W3_SB3L',l]if t=='SB3L'else aaarr['A1W1_FSL',l])if high else(bbarr['G0W0_SB3L',l]if t=='SB3L'else aaarr['A1W0_FSL',l])for l in ['en','fi']}
       fill(c+'_'+t,donors)
       if c in sel:fill(c+'_'+t+'_NULL',{l:bbarr[c+'_SB3L_NULL',l]for l in ['en','fi']},512)
    labels[decide(arrayz(cs,part,sel),part,sel)]+=1
   k=sum(v for label,v in labels.items()if label.startswith('ESCAPES'))if alt=='ESCAPES'else labels[alt]
   powers[part+':'+alt]=dict(power=k/reps,labels=dict(labels),replicates=reps,passed=k/reps>=.80)
 times={st:max(read(p)['seconds']for p in D.glob(st.upper()+'_RUN*.json'))for st in ['pilotA','pilotB']}
 # Two workers; includes source/key generation, full decoder, observe, null costs.
 A_forecast=times['pilotA']*8/2*1.12
 progress=[line.split()for line in(G/'pilotB.log').read_text().splitlines()if line.startswith('PROGRESS pilotB')]
 marks={int(q[3]):float(q[4])for q in progress}
 clean32=marks[64]-marks[32]
 grid_forecast=clean32*8*1.12
 # Same half-null fraction:pilotA averages18 arms/draw;confirmation averages16. Grid uses measured no-null final32, not the null-heavy first32.
 conf_forecast=times['pilotA']*8/2*1.12*16/18
 ap=all(v['passed']for k,v in powers.items()if k.startswith('A:'));bp=all(v['passed']for k,v in powers.items()if k.startswith('B:'))
 forecast=(A_forecast if ap else 0)+(grid_forecast+conf_forecast if bp else grid_forecast if not reachable else 0)
 cuts=[]
 if forecast>2700:cuts+=['WSUM','TABLE','OLD'];forecast-=grid_forecast*3/28
 if forecast>2700:cuts+=['I_ARC'];forecast-=conf_forecast*4/20
 if forecast>2700:cuts +=[f'G4W{w}'for w in [0,1,2,3,5]];forecast-=grid_forecast*5/28
 if forecast>2700:cuts +=[f'G{d}W5'for d in range(5)];forecast-=grid_forecast*5/28
 ap=all(v['passed']for k,v in powers.items()if k.startswith('A:'));bp=all(v['passed']for k,v in powers.items()if k.startswith('B:'))
 alloc=dict(A_powered=ap,B_powered=bp,reachable=reachable,cuts=cuts,forecast_seconds=forecast,A_main_n=1024,grid_n=512,confirmation_n=1024,null_n=512,forecast_components=dict(A=A_forecast,grid=grid_forecast,confirmation=conf_forecast))
 # Exceeding combined45min is a time blocker, not a false zero.
 if forecast>2700:alloc.update(A_powered=False,B_powered=False,time_forecast_block=True)
 write(D/'POWER.json',dict(alternatives=powers,pilot_selected=sel,reachability=reach,reachable=reachable,allocation=alloc,interpretation='Conditional plug-in alternatives;measured full event tuples transferred from high G33/W1 and low G00/K0/W0, language stratified;full first-match rule including null and paired exact tests. Not boundary-power guarantee.'))
 write(D/'ALLOCATION.json',alloc)
 write(D/'PRE_MAIN.json',dict(protocol_sha256=sha(D/'PROTOCOL.json'),code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},labels_fixed_before_main=True))
 checkpoint('pilot_complete',seconds=time.monotonic()-tic,powers=powers,allocation=alloc)
if __name__=='__main__':run()
