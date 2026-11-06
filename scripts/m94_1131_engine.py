"""Owned detector adapter and complete finite puzzle key consumer."""
from m94_1131_source import *
import ctypes,numpy as np
# Pure historical definitions only; no historical module top-level runs.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'measures'},globals())
def build_detectors():
 for src,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
def structural(ct):
 freq=collections.Counter(sum(ct,[]));total=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(freq),pearson=sum((freq[i]-total/83)**2/(total/83) for i in range(83)),max_count=max(freq.values()))
def invariant_checks(ms):return dict(lengths=ms['lengths'],forks=ms['forks']==36,mask49=ms['mask49'],copies=ms['copies_found']>=12,non_identity=ms['non_identity']>=18,detected=ms['detected']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119,all83=ms['labels']==83)
def F_screen(model,k):
 if model in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE','POSITION_BEND']:
  ss=sizes(model);banks=[]
  for t in range(49):
   states=[]
   for a in range(27):
    # RUN_CYCLE normalizes to CLOCK_TRIADS by induction from reset.
    tag=(t*(t+1)//2 if model=='POSITION_BEND' else t)+k*a
    states.append(sum(ss[:a])+tag%ss[a])
   banks.append(states)
  for t in range(48):
   overlap=set(banks[t])&set(banks[t+1])
   if overlap:return dict(admits_F=True,clock=t,other_clock=t+1,site=min(overlap),proof='Exact occupied-bank intersection over all source symbols and public clocks.')
  return dict(admits_F=False,proof='Each letter has its own disjoint block of size>=2. Every clock advances each occupied site by1 inside that block; neighbouring clocks have disjoint banks. RUN_CYCLE equals clock phase by induction. Exhaustively checked49banks. Naming is injective.',banks_sha256=hashlib.sha256(json.dumps(banks).encode()).hexdigest())
 # A positive existential witness suffices; enumerate all source words of
 # length<=3 in literal state paths. This is a lower witness, never an
 # impossibility conclusion if a larger horizon would be needed.
 states=[(initial(model,k),())];outputs=[]
 for t in range(3):
  layer={};nxt=[]
  for state,word in states:
   for a in range(27):
    z,st=step(model,k,state,a,t);layer.setdefault(z,word+(a,))
    if t<2:nxt.append((st,word+(a,)))
  outputs.append(layer)
  if t:
   common=set(outputs[t-1])&set(layer)
   if common:
    z=min(common);return dict(admits_F=True,clock=t-1,other_clock=t,site=z,source_words=[list(outputs[t-1][z]),list(layer[z])],proof='Two explicitly encoded source paths attain the same site at neighbouring clocks in different bodies; independent literal replay required.')
  states=nxt
 return dict(admits_F=None,status='UNRESOLVED_F',proof='No witness by3; no negative conclusion.')

def census(model,ct,label,n=83,A=27,switch=49,cap=30,keep_text=True):
 clock('consumer_before',model=model,label=label);start=time.monotonic();solutions=[];tested=0;complete=True
 for k in range(4):
  for u in range(1,n):
   if math.gcd(u,n)!=1:continue
   for v in range(n):
    if tested%128==0 and time.monotonic()-start>=cap:complete=False;break
    tested+=1;key=[k,u,v];pt=decode(model,key,ct,n,A,switch)
    if pt is not None:solutions.append(dict(key=key,plaintext=pt))
   if not complete:break
  if not complete:break
 op=G/f'outputs/{label}.json';write(op,dict(status='COMPLETE' if complete else 'CAPPED',model=model,tested=tested,keys=len(solutions),solutions=solutions,seconds=time.monotonic()-start))
 rec=dict(status='COMPLETE' if complete else 'CAPPED',model=model,tested=tested,keys=len(solutions),seconds=time.monotonic()-start,cap=cap,output=pin(op));write(G/f'outputs/{label}.call.json',rec)
 with (R/'CALLS1131.jsonl').open('a') as f:f.write(json.dumps(dict(label=label,**rec))+'\n')
 return rec,solutions if keep_text else None
