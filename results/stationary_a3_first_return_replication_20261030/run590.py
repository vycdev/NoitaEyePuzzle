import itertools, random, json, time, sys, os
from collections import defaultdict, Counter
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent
LAWS=((1,1,1),(3,2,1),(6,1,1))
def inv(p):
 q=[0]*len(p)
 for i,x in enumerate(p): q[x]=i
 return tuple(q)
def legal(u,r): return all(u[a][b]!=r[a] for a in range(len(r)) for b in r)
def physical(u,r,fork,laws=LAWS):
 n=len(u[0]); A=len(r); sums=[[[0]*8 for _ in range(3)] for _ in laws]
 for word in itertools.product(range(A), repeat=8):
  x=tuple(u[fork[0]]); y=tuple(u[fork[1]]); ix=inv(x); sigma=tuple(y[ix[i]] for i in range(n)); live=True
  weights=[__import__('math').prod(w[a] for a in word) for w in laws]
  for j,a in enumerate(word):
   assert tuple(sigma[z] for z in x)==y
   assert (x==y)==(u[fork[0]]==u[fork[1]])
   assert all(x[r[b]]!=x[u[b][r[a]]] and y[r[b]]!=y[u[b][r[a]]] for b in range(A))
   eq=x[r[a]]==y[r[a]]
   for k,weight in enumerate(weights):
    sums[k][0][j]+=weight*eq
    sums[k][1][j]+=weight*live
    sums[k][2][j]+=weight*(live and eq)
   live=live and not eq
   x=tuple(x[t] for t in u[a]);y=tuple(y[t] for t in u[a])
 return sums
def dp(u,r,fork,law, mutation=None):
 n=len(u[0]); a,b=fork; iu=[inv(z) for z in u]; initial=tuple(iu[a][u[b][i]] for i in range(n)); allstate={initial:1}; live={initial:1}; out=[[],[],[]]; den=sum(law)
 for j in range(8):
  occ=event=0; risk=sum(live.values())*den
  nxt=defaultdict(int); killed=defaultdict(int)
  for states, dest, islive in ((allstate,nxt,False),(live,killed,True)):
   for d,m in states.items():
    for c,w in enumerate(law):
     if mutation=='orientation': nd=tuple(u[c][d[iu[c][i]]] for i in range(n))
     else: nd=tuple(iu[c][d[u[c][i]]] for i in range(n))
     hit=(nd if mutation=='after' else d)[r[c]]==r[c]
     if not islive:
      occ+=m*w*hit;dest[nd]+=m*w
     elif hit: event+=m*w
     else: dest[nd]+=m*w
  scale=den**(7-j)
  out[0].append(occ*scale);out[1].append(risk*scale);out[2].append(event*scale)
  allstate=nxt;live=killed
 return out
def frac(a,b): return str(F(a,b)) if b else None
def result(v):
 occ,risk,hit=v; hs=[F(a,b) if b else None for a,b in zip(hit,risk)]
 if any(h is None for h in hs): cls='undefined'
 elif all(hs[i]<=hs[i+1] for i in range(7)) and len(set(hs))>1:cls='rising'
 elif all(hs[i]>=hs[i+1] for i in range(7)) and len(set(hs))>1:cls='falling'
 elif len(set(hs))==1:cls='constant'
 else: cls='nonmonotone'
 er=sum(risk[:4]);lr=sum(risk[4:]);eh=sum(hit[:4]);lh=sum(hit[4:]); H=frac(lh*er,lr*eh) if er and lr and eh else None
 return {'occupancy_mass':occ,'risk_mass':risk,'first_mass':hit,'early':frac(eh,er),'late':frac(lh,lr),'H':H,'classification':cls}
def archived():
 d=json.loads((P.parent/'marathon26_return_timing_20261030/THEORY.json').read_text())
 return [x['key'] for x in d['counterexamples']]
def witness2():
 d=json.loads((P.parent/'rising_hazard_theory_20261030/T2_MINIMAL_WITNESS.json').read_text());return {'actions':d['U'],'read':d['read']}
def compute(k,fork,laws):
 u=k['actions'];r=k['read'];assert legal(u,r)
 p=physical(u,r,fork,laws)
 for i,w in enumerate(laws): assert p[i]==dp(u,r,fork,w), (fork,w)
 return [result(x) for x in p]
def abstract(paths):
 # (probability, observed sequence of equality flags); None is censoring.
 risk=[F(0)]*8;event=[F(0)]*8;occ=[F(0)]*8
 for mass,seq in paths:
  live=True
  for i,v in enumerate(seq):
   if v is None: break
   occ[i]+=mass*bool(v);risk[i]+=mass*live;event[i]+=mass*(live and bool(v));live &= not v
 return occ,risk,event
def controls():
 z=F(0);o=F(1)
 v=abstract([(o,[True]*8)]);assert v[1]==[o]+[z]*7 and v[2]==[o]+[z]*7
 v=abstract([(o,[False]*8)]);assert v[1]==[o]*8 and v[2]==[z]*8
 v=abstract([(o,[False]*3+[True]+[False]*4)]);assert v[2][3]==o and sum(v[2][4:])==0
 v=abstract([(o,[True,True,False,True])]);assert sum(v[2])==1 and sum(v[0])==3
 v=abstract([(o,[False,False,None,True])]);assert v[1][:4]==[o,o,z,z]
 survival=F(1); qsd=[]
 for _ in range(8):
  qsd.append((survival*F(1,2))/survival);survival*=F(1,2)
 assert qsd==[F(1,2)]*8
 h1=(F(1,4)+F(3,4))/2;h2=(F(1,2)*F(3,4)*F(1,4)+F(1,2)*F(1,4)*F(3,4))/(F(1,2)*F(3,4)+F(1,2)*F(1,4));assert (h1,h2)==(F(1,2),F(3,8))
 a=archived()[0]; b=witness2();x=compute(a,(0,1),[LAWS[0]])[0];y=compute(b,(0,1),[(1,1)])[0]
 assert x['risk_mass']!=[3**8]*8  # counting recurrent opportunities as first-event risk is detected
 assert (y['early'],y['late'],y['H'])==('13/32','45/92','360/299')
 original=dp(a['actions'],a['read'],(0,1),LAWS[0]); assert dp(a['actions'],a['read'],(0,1),LAWS[0],'orientation')!=original;assert dp(a['actions'],a['read'],(0,1),LAWS[0],'after')!=original
 original2=dp(b['actions'],b['read'],(0,1),(1,1));assert dp(b['actions'],b['read'],(0,1),(1,1),'orientation')!=original2;assert dp(b['actions'],b['read'],(0,1),(1,1),'after')!=original2;assert y['risk_mass']!=[2**8]*8
 # Replay serialized table into freshly emptied owned storage.
 tmp=P/'generated'/'rehearsal.json';tmp.write_text(json.dumps({'a':x,'b':y},sort_keys=True));assert json.loads(tmp.read_text())=={'a':x,'b':y};tmp.unlink(); assert not tmp.exists();tmp.write_text(json.dumps({'a':x,'b':y},sort_keys=True));assert json.loads(tmp.read_text())=={'a':x,'b':y};tmp.unlink()
 return {'abstract':'pass: all return, no return, boundary 4, repeated returns, censoring, QSD 1/2, geometric mixture 1/2 then 3/8','physical_a3_a2':'pass full-word exact vectors, covariance, no-double, nonmerger','mutation_detection':'wrong orientation and after-update detected','export_empty_rebuild':'pass','a2':y}
def keys(n):
 rng=random.Random(590000000+n); accepted=[]; attempts=0
 while len(accepted)<16:
  attempts+=1;u=[]
  for _ in range(3):
   p=list(range(n));rng.shuffle(p);u.append(p)
  if legal(u,[0,2,4]):accepted.append({'actions':u,'read':[0,2,4]})
 return accepted,attempts
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def main():
 mode=sys.argv[1];now=time.monotonic()
 if mode=='control':
  out=controls();out['seconds']=time.monotonic()-now;(P/'CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n');print('controls',out['seconds']);return
 if mode=='pilot':
  k,_=keys(9);compute(k[0],(0,1),LAWS);elapsed=time.monotonic()-now;forecast=elapsed*(48*6+18)*2;remaining=10800-(time.time()-float(sys.argv[2]));out={'seconds_one_largest_configuration':elapsed,'two_full_studies_forecast_seconds':forecast,'delivery_reserve_seconds':1200,'remaining_seconds':remaining,'fits':forecast+1200<remaining};(P/'PILOT.json').write_text(json.dumps(out,indent=2)+'\n');print(out);assert out['fits'];return
 assert mode in ('main','rebuild');data={'spec':json.loads((P/'SPEC.json').read_text()),'archived':[],'panel':[],'acceptance':{}}
 for k in archived():
  rows=[]
  for f in itertools.permutations(range(3),2): rows.append({'fork':f,'laws':compute(k,f,LAWS)})
  data['archived'].append({'key':k,'rows':rows})
 for n in (7,8,9):
  ks,count=keys(n);data['acceptance'][str(n)]={'proposals':count,'accepted':16}
  for idx,k in enumerate(ks):
   rows=[]
   for f in itertools.permutations(range(3),2):rows.append({'fork':f,'laws':compute(k,f,LAWS)})
   data['panel'].append({'N':n,'index':idx,'key':k,'rows':rows})
  print(mode,n,'seconds',round(time.monotonic()-now,2),flush=True)
 directory=P/'generated' if mode=='main' else P/'generated'/'empty_rebuild'
 if mode=='rebuild':
  directory.mkdir(exist_ok=True);assert not list(directory.iterdir())
 path=directory/'panel.json';path.write_text(canonical(data))
 if mode=='rebuild': assert path.read_bytes()==(P/'generated'/'panel.json').read_bytes();print('AGREES')
if __name__=='__main__':main()
