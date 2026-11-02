from common885 import *
import common885 as COMMON
for name in ['common878','common879','common881']:sys.modules[name]=COMMON
import law878 as F,ancestry878 as AS,census878 as CS,counter878 as CT,codec878 as IA,metrics878 as MT,observer881 as O,pipeline878 as P,recount878 as RC,sb878 as SB
# Exact native cycle count, same published <=8-edge simple-cycle definition.
CS.cycles=lambda w:(O.cycles(w),True)
import laws879 as K
from decoder879 import decode as decodeK
from decoder878 import decode as decodeI
from scipy.stats import fisher_exact
import numpy as np
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def binof(d):return next(k for k,(a,b)in enumerate(BINS)if a<=d<=b)
def slots(pt):
 for i,j,f in TREE:
  depth=0
  for t in range(f+1,min(L[i],L[j],f+65)):
   depth=depth+1 if pt[i][t]==pt[j][t]else 0
   yield i,j,t,binof(t-f),min(depth,5)
def depths(pt):
 z=[[0]*6 for _ in range(5)];runs=collections.Counter()
 for i,j,f in TREE:
  n=0
  for t in range(f+1,min(L[i],L[j])):
   eq=pt[i][t]==pt[j][t]
   if eq:n+=1
   elif n:runs[n]+=1;n=0
  if n:runs[n]+=1
 for i,j,t,b,d in slots(pt):z[b][d]+=1
 return z,dict(runs)
def maprow(s):
 r=CT.decorate(CS.measure(s['pt']),s['pt']);r.pop('windows',None)
 r['failures']=[name for name,ok in [('M>=12',r['M']>=12),('largest<=5',r['largest']<=5),('two_unused',len(r['bodies_in_no_class'])>=2),('confinement',r['confinement']==1),('R327..399',327<=r['R']<=399),('J100..122',100<=r['J']<=122)]if not ok]
 return r
KEYS={}
def keybatch(n,base,tag):
 jobs=[dict(trial=base+i,A=27 if i%2==0 else 30)for i in range(n)]
 folder=G/tag;folder.mkdir(exist_ok=True);write(folder/'jobs.json',jobs)
 if not (folder/'bases.jsonl').exists():subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys879.cjs'),str(folder/'jobs.json'),str(folder/'bases.jsonl')],check=True)
 for line in(folder/'bases.jsonl').open():
  b=json.loads(line);KEYS[b['trial']]=b
 return jobs

def key(trial,A,machine):
 if machine=='I_ARC':return dict(IA.make_key(trial,A),kind='IRREG',guard=False)
 b=KEYS[trial]
 if machine=='K_N1':k=K.configure(K.tape(b,1,'K'),3,3)
 else:k=K.configure(K.tape(b,0,'K'),0,0)
 assert not k.get('not_built'),k
 return k

def cipher(pt,k,machine):
 if machine=='I_ARC':
  S=[P.encode(p,k)for p in pt]
  for p,c in zip(pt,S):assert decodeI(c,k)==(p,0)
 else:
  e=[K.encode(k,p)for p in pt];S=[x[0]for x in e]
  for p,c,x in zip(pt,S,e):
   back,g,h=decodeK(c,k);assert back==p and(g,h)==tuple(x[1:])
 assert all(a!=b for c in S for a,b in zip(c,c[1:])),'DOUBLES'
 return S

def observe(S):
 r,H=O.measure(S);P.augment(S,r,H);r.update(closures_exact=True,closures_m_exact=True,Omega=sum(r['gap_counts'][1::2])/sum(r['gap_counts'])if sum(r['gap_counts'])else None)
 return r,H

def packet(s,k,machine,cell,index,stage):
 S=cipher(s['pt'],k,machine);r,H=observe(S);mr=maprow(s)
 r.update(index=index,trial=s['trial'],stage=stage,cell=cell+'__'+machine,law=cell,machine=machine,language=s['language'],book=s['book'],source_hash=digest(s['pt']),packet_hash=digest(S),MAPW=mr['MAPW'],text_R=mr['R'],text_J=mr['J'],text_M=mr['M'],text_largest=mr['largest'],joint_map_late=bool(mr['MAPW']and r['LATE5']),joint_map_cmm5=bool(mr['MAPW']and r['CMm5']))
 return dict(S=S,H=H,row=r,key=k,pt=s['pt'])

def ownnull(p,index):
 # Exactly759 mask/chart/per-body-histogram channel from878.
 P.NATIVE=P.NATIVE or C.CDLL(str(G/'source878.dylib'))
 p['row'].update(generator_inputs=['TA'],parent_hash=None)
 q=P.null_packet(p,index);r,H=observe(q['S']);r.update({k:p['row'][k]for k in ['index','trial','stage','law','machine','language','book','source_hash']});r.update(cell=p['row']['cell']+'_NULL',packet_hash=digest(q['S']),parent_hash=p['row']['packet_hash'],MAPW=p['row']['MAPW'],joint_map_late=bool(p['row']['MAPW']and r['LATE5']),joint_map_cmm5=bool(p['row']['MAPW']and r['CMm5']))
 return dict(S=q['S'],H=H,row=r)

def recount(p):
 r,H=RC.recount(p['S']);assert H==p['H']
 for k,v in r.items():
  if k in ['primary_joint']:continue
  assert p['row'][k]==v,(k,p['row'][k],v)
 return True

def real_source(cell,trial,index,main=True):
 folder=ROOT/'results/k0_redteam_dose_20261102/generated'/('mainplans'if main and cell!='REAL'else'plans')
 plan=read(folder/f'{cell}_{index%512 if main and cell!="REAL"else index%128}.json')
 SB.PLAN=plan;a=0
 while True:
  s=SB.generate(trial+a*1000000,index);a+=1
  if not s['reject_no24']:break
 s.update(attempts=a,generator_inputs=['881 saved main plan','public text']);return s

def summary(rs):
 if not rs:return dict(n=0)
 z=dict(n=len(rs),events={e:sum(bool(r.get(e))for r in rs)for e in ['MAPW','LATE5','CMm5','CMm','JOINT51','joint_map_late','joint_map_cmm5']},first_fail=dict(collections.Counter(r.get('first_fail','')for r in rs)))
 z['median']={f:statistics.median(r[f]for r in rs)for f in ['S2','E8','Omega','R','J','M','largest','passages','closures','closures_m']if all(r.get(f)is not None for r in rs)}
 for f in ['bins','gap_counts']:z[f]=[statistics.median(r[f][j]for r in rs)for j in range(len(rs[0][f]))]
 z['mean_gaps']=[statistics.mean(r['gap_counts'][j]for r in rs)for j in range(11)]
 z['S2_band']=sum(45<=r['S2']<=95 for r in rs);z['Omega_placement']=sum(r['Omega']<=60/132 for r in rs)/len(rs)
 z['languages']={l:dict(n=len(v:=[r for r in rs if r['language']==l]),LATE5=sum(r['LATE5']for r in v),CMm5=sum(r['CMm5']for r in v),joint_map_late=sum(r.get('joint_map_late',False)for r in v))for l in ['en','fi']}
 return z
