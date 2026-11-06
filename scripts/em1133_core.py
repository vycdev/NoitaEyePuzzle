"""Reusable necessary physical-edge screen. No Eye-packet reader.

The kernel accepts certified forward-cell relation supersets. It proves
exclusion, never source feasibility: different facts may use different paths.
Any supplied relation can be exact or conservatively enlarged; this is explicit.
"""
from em1133_literal2 import *
import numpy as np
ALL=MODELS+ROUND2
STATIC={'SINGLETON_CLOCK','CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE','POSITION_BEND'}
def contexts(lengths,switch=49):
 return {(0 if t<switch else b,0 if t+1<switch else b) for b,l in enumerate(lengths) for t in range(l-1)}
def relations(model,k,lengths=L,n=83,A=27,switch=49):
 """Sound forward relations; exact on static cells, local-state relaxation otherwise."""
 maps={c:np.zeros((n,n),dtype=bool) for c in contexts(lengths,switch)}
 if model in STATIC:
  for b,l in enumerate(lengths):
   for t in range(l-1):
    banks=[]
    for tt in [t,t+1]:
     bank=[]
     for a in range(A):
      z,_=step(model,k,initial(model,k,n,A),a,tt,n,A);bank.append(z if tt<switch else chart(b,k,n)[z])
     banks.append(bank)
    ctx=(0 if t<switch else b,0 if t+1<switch else b);maps[ctx][np.ix_(*banks)]=True
  return maps
 # Every reachable local state is contained in this symbolic envelope.
 # Rotor phases are independent free variables here; constraints below use
 # only recurrence invariants, so forgotten histories cannot delete a key.
 raw=np.ones((n,n),dtype=bool)
 if model in ['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD','SINGLETON_VOWEL']:
  ss=sizes(model,n,A);off=list(itertools.accumulate([0]+list(ss)))
  for a,m in enumerate(ss):
   raw[off[a]:off[a+1],off[a]:off[a+1]]=False
   for phase in range(m):
    if model=='EDGE_ROTORS':dest=[(phase+1)%m]
    elif model=='WORD_ERASE':dest=[(phase+inc)%m for inc in range(1,m)] if m>1 else [0]
    elif model=='SINGLETON_WORD':dest=[(phase+1+(1+a%3)*(a==A-1))%m]
    else:dest=[(phase+1+(1+a%3)*(a==A-1)+(1+a%2)*(a in [0,4,8,14,20]))%m]
    raw[off[a]+phase,[off[a]+d for d in dest]]=True
  if model=='WORD_ERASE':
   # Space rotor can only change on space, whose update erases all rotors.
   # Thus its emitted phase is always0. After a space every next phase is0.
   raw[off[-2]+1:,:]=False;raw[:,off[-2]+1:]=False;raw[off[-2],:]=False;raw[off[-2],off[:-1]]=True
 for b,l in enumerate(lengths):
  for t in range(l-1):
   c=0 if t<switch else b;d=0 if t+1<switch else b
   pc=np.arange(n) if c==0 else np.array(chart(c,k,n));pd=np.arange(n) if d==0 else np.array(chart(d,k,n))
   maps[c,d][np.ix_(pc,pd)]|=raw
 return maps

def screen(relations_by_k,facts,n=83):
 keys=[(u,v) for u in range(1,n) if math.gcd(u,n)==1 for v in range(n)]
 pos=np.array([[(pow(u,-1,n)*(g-v))%n for g in range(n)] for u,v in keys],dtype=np.int16)
 rows=[];surv=[];first=[]
 for k,maps in enumerate(relations_by_k):
  ok=np.ones(len(keys),dtype=bool);reasons=np.full(len(keys),-1,dtype=np.int16);counts=[]
  for fi,f in enumerate(facts):
   g,h,c,d=f['edge'];mat=maps.get((c,d),np.zeros((n,n),dtype=bool));allowed=mat[pos[:,g],pos[:,h]];reasons[ok&~allowed]=fi;ok&=allowed;counts.append(int(ok.sum()))
  surv.extend([[k,*keys[i]] for i in np.flatnonzero(ok)]);rows.append(dict(k=k,survivors=int(ok.sum()),after_each_fact=counts));first.extend(map(int,reasons))
 return dict(domain=len(keys)*len(relations_by_k),survivors=len(surv),keys=surv,rows=rows,first_rejecting_fact=first)
def literal_relation(model,k,lengths,n,A,switch):
 mats={c:np.zeros((n,n),dtype=bool) for c in contexts(lengths,switch)}
 for b,l in enumerate(lengths):
  for word in itertools.product(range(A),repeat=l):
   ct=literal2(model,[k,1,0],[[] for _ in range(b)]+[word],n,A,switch)[b]
   for t in range(l-1):mats[0 if t<switch else b,0 if t+1<switch else b][ct[t],ct[t+1]]=True
 return mats

def validate():
 clock('corescreen_controls_before');rows=[]
 # Twelve exact reduced kernel comparisons use literal forward relations;
 # direct literal enumeration of every affine key is the independent oracle.
 for i in range(12):
  model=ALL[i%len(ALL)];n=5+(i%2)*2;A=2;ls=[3,3];sw=1+i%2
  mats=[literal_relation(model,k,ls,n,A,sw) for k in range(4)]
  rng=random.Random(1133001000+i);key=[i%4,1,2];pt=[[rng.randrange(A) for _ in range(l)] for l in ls];ct=literal2(model,key,pt,n,A,sw);facts=[dict(edge=[ct[b][t],ct[b][t+1],0 if t<sw else b,0 if t+1<sw else b]) for b,l in enumerate(ls) for t in range(l-1)]
  found=screen(mats,facts,n)['keys'];expected=[]
  for k in range(4):
   for u in range(1,n):
    if math.gcd(u,n)>1:continue
    for v in range(n):
     # Explicit literal word outputs, followed by a scan with no matrix lookup.
     edges=set()
     for b,l in enumerate(ls):
      for word in itertools.product(range(A),repeat=l):
       out=literal2(model,[k,u,v],[[] for _ in range(b)]+[word],n,A,sw)[b]
       edges.update((out[t],out[t+1],0 if t<sw else b,0 if t+1<sw else b) for t in range(l-1))
     if all(tuple(f['edge']) in edges for f in facts):expected.append([k,u,v])
  assert found==expected
  # Sound envelope must contain every literal edge, including dynamic rules.
  for k in range(4):
   upper=relations(model,k,ls,n,A,sw)
   assert all(np.all(~m|upper[c]) for c,m in mats[k].items())
  rows.append(dict(case=i,model=model,n=n,A=A,lengths=ls,keys=len(found),literal_agreement=True))
 write(R/'CORESCREEN_REDUCED1133.json',dict(cases=rows,disagreements=0))
 # Proven fault premises precede calling the screen. n=5,A=2 static clock
 # has no repeated raw site at adjacent clocks (all blocks have size>=2).
 faults=[]
 for n,A in [(5,2),(7,2)]:
  model='CLOCK_TRIADS';ls=[4,4];sw=10
  literal=literal_relation(model,0,ls,n,A,sw);assert all(not m.diagonal().any() for m in literal.values())
  premise=dict(n=n,A=A,proof='Every glyph naming is injective; each disjoint source block has size>=2 and advances1. No consecutive identical glyph is possible.',independent_literal_exhaustion=True)
  write(R/f'CORESCREEN_FAULT_PREMISE_{n}1133.json',premise)
  result=screen([relations(model,k,ls,n,A,sw) for k in range(4)],[dict(edge=[0,0,0,0])],n);assert result['survivors']==0
  faults.append(dict(premise=premise,survivors=0))
 plants=[]
 for i in range(6):
  model=['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD'][i%3];rng=random.Random(1133002000+i);key=[i%4,1+rng.randrange(82),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=encode(model,key,pt);assert ct==literal2(model,key,pt)
  facts=[dict(edge=[ct[b][t],ct[b][t+1],0 if t<49 else b,0 if t+1<49 else b]) for b,l in enumerate(L) for t in range(l-1)]
  result=screen([relations(model,k) for k in range(4)],facts);assert key in result['keys'];write(G/f'answers/core_plant_{i}.json',dict(seed=1133002000+i,model=model,key=key,plaintext=pt,ciphertext=ct))
  plants.append(dict(model=model,seed=1133002000+i,key_retained=True,characters=sum(L),literal_reencryption=True))
 write(R/'CORESCREEN_CONTROLS1133.json',dict(status='PASS',reduced=12,full_size_plants=plants,faults=faults,Eye_reads=0))
def main():
 validate();clock('corescreen_apply_before');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];results=[]
 for model in ALL:
  mats=[relations(model,k) for k in range(4)];result=screen(mats,facts);keys=result.pop('keys');reject=result.pop('first_rejecting_fact');write(G/f'{model}_core_keys.json',keys);write(G/f'{model}_core_rejection.json',reject)
  if model=='SINGLETON_CLOCK':assert result['survivors']==0
  result.update(model=model,status='CORE_EXCLUDED' if not keys else 'CORE_SCREEN_OPEN',relation='EXACT_STATIC_CELLS' if model in STATIC else 'SOUND_LOCAL_STATE_ENVELOPE',survivor_file=pin(G/f'{model}_core_keys.json'),rejection_file=pin(G/f'{model}_core_rejection.json'))
  results.append(result);print(model,result['survivors'],flush=True)
 write(R/'CORESCREEN1133.json',dict(status='VALIDATED_NECESSARY_SCREEN',fact_count=len(facts),rows=results,scope='Certified exclusions under933 framing and chart-context tags. Dynamic survivor counts are conservative local-state-envelope screen counts, not exact reachable-edge feasibility. No ring equations or actual Eye packet read.',Eye_reads=0))
 clock('stage1_complete');checkpoint('stage1 validated physical-edge prescreen all eighteen designs')
if __name__=='__main__':main()
