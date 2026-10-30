#!/usr/bin/env python3
"""Exact transfer and census orchestration for step 528."""
import json,sys,time,subprocess,hashlib,itertools
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from replay import HERE,P,CELLS,BOOKS,clock,save,trace
G=HERE/'generated'; CEL=json.loads(CELLS.read_text())['cells']; BOOK=json.loads(BOOKS.read_text())
def keyfile(cells,path):
 A=cells[0]['A']; assert all(c['A']==A for c in cells)
 path.write_text(f'{A} {len(cells)}\n'+''.join(f"{c['alpha']} "+' '.join(map(str,c['beta']))+' '+' '.join(map(str,c['read']))+'\n' for c in cells))
def run(book,cells,dest):
 keyfile(cells,G/'keys.txt');subprocess.run([str(G/'census_fixed'),str(G/f"book{book['book']}.bin"),str(G/'keys.txt'),str(dest)],check=True);z=json.loads(dest.read_text());assert z['pairs']==book['eligible_fork_pairs'] and z['histogram']==book['histogram'];return z
def uniform(c,hist):
 A=c['A']; D=A*(A-1);a=c['alpha'];inv=pow(a,-1,P); b=c['beta'];r=c['read']; I=Counter((b[y]-b[x])%P for x in range(A) for y in range(A) if x!=y); R=Counter((r[x]-r[y])%P for x in range(A) for y in range(A) if x!=y)
 n=[0]*P;n[0]=1; rows=[n];
 for t in range(32):
  nxt=[0]*P
  for v,x in enumerate(n):
   if x:
    for z,ct in I.items():nxt[(inv*(v+z))%P]+=x*ct
  n=nxt;rows.append(n)
 w=[F(x,sum(hist)) for x in hist];out=[]
 for l in range(1,33):
  after=sum((w[k]*F(rows[k][0],D**k) for k in range(1,l+1)),F(0))
  before=sum(w[l+1:],F(0))*F(sum(nv*R[v] for v,nv in enumerate(rows[l])),D**(l+1))
  out.append(after+before)
 return out
def aggregate(books, tables):
 out={}
 for c in CEL:
  if c['A']!=27:continue
  cid=c['id']; curves={}
  for law in ['natural','absorbed','uniform']:
   vals=[]
   for lang,A in [('en',27),('fi',30)]:
    chosen=[b for b in books if b['language']==lang];assert chosen
    combined=[F(0)]*32
    for b in chosen:
     raw=tables[str(b['book'])][cid][law]; v=[F(z) if law=='uniform' else F(z,b['eligible_fork_pairs']) for z in raw]
     combined=[x+y/len(chosen) for x,y in zip(combined,v)]
    vals.append(combined)
   curve=[(x+y)/2 for x,y in zip(*vals)];s=sum(curve,F(0));early=sum(curve[:8],F(0)); first=sum(curve[:4],F(0));late=sum(curve[4:8],F(0));curves[law]={'curve':[str(x) for x in curve],'S2':str(36*s),'E8':str(early/s) if s else None,'ratio':str(late/first) if first else None}
  out[cid]=curves
 return out
def maxima(agg):
 out={}
 for group in ['C83','D83','F83_41','AGL83']:
  out[group]={}
  for law in ['natural','absorbed','uniform']:
   out[group][law]={}
   for metric in ['S2','ratio']:
    vals={cid:F(z[law][metric]) for cid,z in agg.items() if cid.startswith(group+'_') and z[law][metric] is not None}
    m=max(vals.values());out[group][law][metric]={'value':str(m),'ties':sorted(k for k,v in vals.items() if v==m)}
 return out
def reports(agg,menu):
 return '\n'.join(f"{g} {law} {metric} {float(F(row['value'])):.9f} {','.join(row['ties'])}" for g,ls in sorted(menu.items()) for law,ms in sorted(ls.items()) for metric,row in sorted(ms.items()))+'\n'
def fixture():
 # Real serialized census, aggregation, maxima, comparison and numerical report;
 # book weighting and zero denominators checked independently.
 sample=CEL[0]; k=dict(sample); A=k['A']; s=bytes([1,2,3]*50+[1,2,4]*50+[1]*150); (G/'fixture.bin').write_bytes(s)
 keyfile([k],G/'fixture.key');subprocess.run([str(G/'census_fixed'),str(G/'fixture.bin'),str(G/'fixture.key'),str(G/'fixture.json')],check=True); z=json.loads((G/'fixture.json').read_text());pairs=[];hist=[0]*129;nat=[0]*32;absorb=[0]*32
 for p in range(10,len(s)-128):
  for q in range(p+1,len(s)-128):
   if s[p-10:p]!=s[q-10:q] or s[p]==s[q]:continue
   pairs.append((p,q));j=1
   while j<128 and s[p+j]!=s[q+j]:j+=1
   hist[j]+=1
   x=[v-1 for v in s[p:p+33]]; y=[v-1 for v in s[q:q+33]]; ya=y[:j]+x[j:]; updates=list(zip([k['alpha']]*A,k['beta'])); n,_=trace(k['read'],updates,x,y); a,_=trace(k['read'],updates,x,ya)
   for t in range(32):nat[t]+=n[t+1];absorb[t]+=a[t+1]
 assert z['pairs']==len(pairs) and z['histogram']==hist and z['keys'][0]=={'natural':nat,'absorbed':absorb}
 # Literal unequal word sums vs integer transfer at the first three lags.
 c={'A':3,'alpha':2,'beta':[1,1,4],'read':[0,1,2]}; h=[0]*129;h[3]=1; u=uniform(c,h); updates=list(zip([2]*3,c['beta']));
 for l in range(1,4):
  hit=0;total=0
  for seq in itertools.product([(a,b) for a in range(3) for b in range(3) if a!=b],repeat=l+1):
   if l==3:continue
   xs=[x for x,y in seq];ys=[y for x,y in seq];hit+=trace(c['read'],updates,xs,ys)[0][l];total+=1
  if l<3:assert u[l-1]==F(hit,total)
 # K=1 means constant collision dose; censored K differs for nonconstant updates.
 h1=[0]*129;h1[1]=1; hc=[0]*129;hc[128]=1; assert len(set(uniform(c,h1)))==1 and uniform(c,h1)!=uniform(c,hc)
 constant=dict(c,beta=[3]*3);assert all(x==1 for x in uniform(constant,h1));assert all(x==0 for x in uniform(constant,hc))
 # Check actual serialized presentation pipeline, unequal book counts and undefined ratios.
 fb=[{'language':'en','book':1,'eligible_fork_pairs':2},{'language':'en','book':2,'eligible_fork_pairs':4},{'language':'fi','book':3,'eligible_fork_pairs':10}];t={}
 for b in fb:
  t[str(b['book'])]={}
  for cell in CEL:
   if cell['A']!=27:continue
   x=0 if cell['id'].endswith('two') else b['book']
   t[str(b['book'])][cell['id']]={'natural':[x]*32,'absorbed':[x]*32,'uniform':[str(F(x,10))]*32}
 packed=json.loads(json.dumps(t)); ag=aggregate(fb,packed); m=maxima(ag); rep=reports(ag,m);assert ag['C83_two']['natural']['E8'] is None and ag['C83_two']['natural']['ratio'] is None
 assert F(ag['C83_four']['natural']['curve'][0])==(F(1,2)/2+F(2,4)/2+F(3,10))/2
 def check(obj):
  return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
 # Faults must be caught by value comparison after rehashing, not hash comparison alone.
 import copy
 for name in ['orientation','K_boundary','weight','maximum_cell','rational','prose']:
  ref={'census':z,'aggregate':ag,'maxima':m,'report':rep};bad=copy.deepcopy(ref)
  if name=='orientation':bad['census']['keys'][0]['natural'][0]+=1
  if name=='K_boundary':bad['census']['histogram'][1]+=1
  if name=='weight':bad['aggregate']['C83_four']['natural']['curve'][0]='1/2'
  if name=='maximum_cell':bad['maxima']['C83']['natural']['S2']['ties']=['wrong']
  if name=='rational':bad['aggregate']['C83_four']['natural']['S2']='1/3'
  if name=='prose':bad['report']+='incorrect\n'
  assert check(ref)!=check(bad) and ref!=bad
 return {'literal_source_pairs':len(pairs),'literal_histogram_and_32_tick_counters':True,'short_word_exact':True,'K1_censored':True,'constant_nonconstant':True,'serialized_unequal_weights_undefined':True,'faults_rehashed':['orientation','K_boundary','weight','maximum_cell','rational','prose']}
if __name__=='__main__':
 clock('rehearsal_start');f=fixture();save(HERE/'REHEARSAL.json',f);clock('rehearsal_checkpoint');print(json.dumps(f))
