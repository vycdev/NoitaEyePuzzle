from common894 import *
import law894 as F,census894 as CS,counter894 as CT,codec894 as IA,observer894 as O,pipeline894 as P,recount894 as RC,sb894 as SB,laws894 as K
from decoder894i import decode as decodeI
from decoder894k import decode as decodeK
from scipy.stats import fisher_exact,binomtest
import numpy as np
CS.cycles=lambda w:(O.cycles(w),True)
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
KEYS={}
def keybatch(n,base,tag):
 jobs=[dict(trial=base+i,A=27 if i%2==0 else 30)for i in range(n)];folder=G/tag;folder.mkdir(exist_ok=True);write(folder/'jobs.json',jobs)
 if not(folder/'bases.jsonl').exists():
  with(folder/'node.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys894.cjs'),str(folder/'jobs.json'),str(folder/'bases.jsonl')],check=True,stdout=log,stderr=subprocess.STDOUT)
 for line in(folder/'bases.jsonl').open():
  b=json.loads(line);KEYS[b['trial']]=b
def key(trial,A,m):
 if m=='I_ARC':return dict(IA.make_key(trial,A),kind='IRREG',guard=False)
 return K.configure(K.tape(KEYS[trial],1,'K'),3,3)
def cipher(pt,k,m):
 if m=='I_ARC':
  S=[P.encode(p,k)for p in pt]
  for p,c in zip(pt,S):assert decodeI(c,k)==(p,0)
 else:
  z=[K.encode(k,p)for p in pt];S=[x[0]for x in z]
  for p,c,v in zip(pt,S,z):assert decodeK(c,k)==(p,v[1],v[2])
 assert all(a!=b for c in S for a,b in zip(c,c[1:])),'DOUBLES'
 return S
def observe(S):
 r,H=O.measure(S);P.augment(S,r,H);r.update(closures_exact=True,closures_m_exact=True,Omega=sum(r['gap_counts'][1::2])/sum(r['gap_counts'])if sum(r['gap_counts'])else None);return r,H
MAPCACHE={}
def maprow(s):
 h=digest(s['pt'])
 if h not in MAPCACHE:
  if len(MAPCACHE)>128:MAPCACHE.clear()
  MAPCACHE[h]=CT.decorate(CS.measure(s['pt']),s['pt'])
 return MAPCACHE[h]
def depths(pt):
 z=[[0]*6 for _ in BINS]
 for a,b,f in TREE:
  depth=0
  for t in range(f+1,min(L[a],L[b],f+65)):
   depth=depth+1 if pt[a][t]==pt[b][t]else 0
   bi=next(i for i,(lo,hi)in enumerate(BINS)if lo<=t-f<=hi);z[bi][min(depth,5)]+=1
 return z
def forecast(pt):
 tab=read(ROOT/'results/threaded_ancestry_20261102/YIELD.json')['pooled_table'];z=depths(pt)
 return {m:[sum(z[b][d]*tab[m][b][d]['rate']for d in range(6))for b in range(5)]for m in tab}
def real_source(cell,trial,index):
 folder=ROOT/'results/k0_redteam_dose_20261102/generated'/('plans'if cell=='REAL'else'mainplans');SB.PLAN=read(folder/f'{cell}_{index%128 if cell=="REAL"else index%512}.json');a=0
 while a<100:
  s=SB.generate(trial+a*1000000,index);a+=1
  if not s['reject_no24']:s.update(attempts=a,generator_inputs=['881 saved '+cell+' plan','public text']);return s
 raise AssertionError('REAL source rejection cap')
def makepacket(s,k,m,law,index,stage,S=None):
 if S is None:S=cipher(s['pt'],k,m)
 r,H=observe(S);mr=maprow(s)
 r.update(index=index,trial=s['trial'],stage=stage,cell=law+'__'+m,law=law,machine=m,language=s['language'],book=s['book'],source_hash=digest(s['pt']),packet_hash=digest(S),MAPW=mr['MAPW'],text_R=mr['R'],text_J=mr['J'],text_M=mr['M'],text_largest=mr['largest'],joint_map_late=bool(mr['MAPW']and r['LATE5']),joint_map_cmm5=bool(mr['MAPW']and r['CMm5']))
 return dict(S=S,H=H,row=r,key=k,pt=s['pt'])
def ownnull(p,index):
 P.NATIVE=P.NATIVE or C.CDLL(str(G/'source894.dylib'));p['row']['generator_inputs']=['synthetic REAL control'];return P.null_packet(p,index)
def recount(p):
 r,H=RC.recount(p['S']);assert H==p['H'],'DETECTOR_RECOUNT'
 for k,v in r.items():
  if k!='primary_joint':assert p['row'][k]==v,(k,p['row'][k],v)
 assert p['row']['JOINT51']==bool(p['row']['LATE5']and 2<=r['gap_counts'][0]<=8 and 3<=r['gap_counts'][1]<=15 and 18<=r['gap_counts'][2]<=34),'JOINT51'
def summary(rs):
 if not rs:return dict(n=0)
 return dict(n=len(rs),events={e:sum(bool(r.get(e))for r in rs)for e in ['MAPW','LATE5','CMm5','CMm','JOINT51','joint_map_late','joint_map_cmm5']},first_fail=dict(collections.Counter(r['first_fail']for r in rs)),S2_band=sum(45<=r['S2']<=95 for r in rs),median={f:statistics.median(r[f]for r in rs)for f in ['S2','R','J','M','largest']},bins=[statistics.median(r['bins'][b]for r in rs)for b in range(5)],gap_medians=[statistics.median(r['gap_counts'][b]for r in rs)for b in range(11)],gap_mean=[statistics.mean(r['gap_counts'][b]for r in rs)for b in range(11)])
def paired(a,b,e):
 x={r['index']:r for r in a};y={r['index']:r for r in b};ids=sorted(x.keys()&y.keys());w=sum(x[i][e]and not y[i][e]for i in ids);l=sum(y[i][e]and not x[i][e]for i in ids)
 return dict(n=len(ids),wins=w,losses=l,p=float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.)
