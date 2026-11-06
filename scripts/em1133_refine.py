"""Tight local recurrence relations, with literal witnesses for every survivor."""
from em1133_core import *
def tight(model,k,lengths=L,n=83,A=27,switch=49):
 if model in STATIC or model in ['EDGE_ROTORS','WORD_ERASE']:return relations(model,k,lengths,n,A,switch)
 maps={c:np.zeros((n,n),dtype=bool) for c in contexts(lengths,switch)}
 if model in ['MATCH_TC','LAG_MATCH_TC','LIFT_TC166']:
  raw=np.zeros((n,n),dtype=bool)
  for q in range(n):raw[q,[tc_table(k,n,A)[a][q] for a in range(A)]]=True
  for c,d in maps:
   pc=np.arange(n) if c==0 else np.array(chart(c,k,n));pd=np.arange(n) if d==0 else np.array(chart(d,k,n));maps[c,d][np.ix_(pc,pd)]=raw
  return maps
 ss=np.array(sizes(model,n,A));offs=np.array([sum(ss[:a]) for a in range(A)])
 for ctx in maps:
  times=sorted({t for b,l in enumerate(lengths) for t in range(l-1) if (0 if t<switch else b,0 if t+1<switch else b)==ctx})
  samples=[]
  for t in times:
   if model in ['WORD_PRISM','SINGLETON_WORD']:samples.extend((t,w,0,0,0) for w in range(t+1))
   elif model in ['VOWEL_PRISM','SINGLETON_VOWEL']:samples.extend((t,w,v,0,0) for w in range(t+1) for v in range(t-w+1))
   elif model=='CHANGE_PRISM':samples.extend((t,0,0,c,d) for c in range(max(1,t)) for d in ([0] if t==0 else [0,1]))
   elif model=='PAIR_SPECTRUM' or model=='CONTEXT_CUT':samples.extend((t,0,0,0,p) for p in ([-1] if t==0 else range(A)))
   else:raise ValueError(model)
  T,W,V,C,P=np.array(samples,dtype=np.int16).T
  raw=np.zeros((n,n),dtype=bool)
  for a in range(A):
   if model in ['WORD_PRISM','SINGLETON_WORD']:fa=T+(1+a%3)*W+k*a
   elif model in ['VOWEL_PRISM','SINGLETON_VOWEL']:fa=T+(1+a%3)*W+(1+a%2)*V+k*a
   elif model=='CHANGE_PRISM':fa=T+(1+a%3)*C+k*a
   elif model=='PAIR_SPECTRUM':fa=T+(P+1)*(a+1)+(P+1)**2+k*a
   else:fa=np.where(P==a,0,1+(P+1+k)%max(1,int(ss[a])-1))
   x=offs[a]+fa%ss[a]
   for b in range(A):
    if model in ['WORD_PRISM','SINGLETON_WORD']:fb=T+1+(1+b%3)*(W+(a==A-1))+k*b
    elif model in ['VOWEL_PRISM','SINGLETON_VOWEL']:fb=T+1+(1+b%3)*(W+(a==A-1))+(1+b%2)*(V+(a in [0,4,8,14,20]))+k*b
    elif model=='CHANGE_PRISM':fb=T+1+(1+b%3)*(C+P)+k*b
    elif model=='PAIR_SPECTRUM':fb=T+1+(a+1)*(b+1)+(a+1)**2+k*b
    else:fb=0 if a==b else 1+(a+1+k)%max(1,int(ss[b])-1)
    y=offs[b]+fb%ss[b];raw[x,y]=True
  c,d=ctx;pc=np.arange(n) if c==0 else np.array(chart(c,k,n));pd=np.arange(n) if d==0 else np.array(chart(d,k,n));maps[ctx][np.ix_(pc,pd)]=raw
 return maps

def main():
 clock('corescreen_tight_controls_before')
 # Before committed-fact application, compare the tightened envelopes with
 # all literal paths on twelve reduced cases, plus all six full-size plants.
 tests=[]
 for i in range(12):
  model=[m for m in ALL if m not in STATIC][i%12];n=7;A=3;ls=[3,3];sw=1
  for k in range(4):
   exact=literal_relation(model,k,ls,n,A,sw);upper=tight(model,k,ls,n,A,sw)
   assert all(np.all(~m|upper[c]) for c,m in exact.items()),(model,k)
  tests.append(dict(model=model,complete_literal_containment=True))
 for i in range(6):
  plant=read(G/f'answers/core_plant_{i}.json');m=plant['model'];key=plant['key'];ct=plant['ciphertext'];maps=tight(m,key[0])
  for b,l in enumerate(L):
   for t in range(l-1):
    p=pow(key[1],-1,83);x=(p*(ct[b][t]-key[2]))%83;y=(p*(ct[b][t+1]-key[2]))%83;assert maps[0 if t<49 else b,0 if t+1<49 else b][x,y]
 write(R/'CORESCREEN_TIGHT_CONTROLS1133.json',dict(reduced=tests,full_plants_retained=6,passed=True))
 assert (R/'PINS1133.json').exists();clock('corescreen_tight_apply_before');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];results=[]
 for model in ALL:
  maps=[tight(model,k) for k in range(4)];r=screen(maps,facts);keys=r.pop('keys');reject=r.pop('first_rejecting_fact');write(G/f'{model}_core_keys.json',keys);write(G/f'{model}_core_rejection.json',reject);write(G/f'{model}_relations.json',{str(k):{str(c):np.flatnonzero(mat).tolist() for c,mat in mats.items()} for k,mats in enumerate(maps)})
  r.update(model=model,status='CORE_EXCLUDED' if not keys else 'CORE_SCREEN_OPEN',survivor_file=pin(G/f'{model}_core_keys.json'),rejection_file=pin(G/f'{model}_core_rejection.json'),relations=pin(G/f'{model}_relations.json'))
  results.append(r);print(model,r['survivors'],flush=True)
 write(R/'CORESCREEN_TIGHT1133.json',dict(rows=results,scope='Necessary physical consecutive-emission relations with source history projected to exactly relevant counters, or a sound rotor/TC state envelope. Zero is certified; nonzero requires literal existential-edge witness completion.',Eye_reads=0))
 clock('corescreen_tight_complete')
if __name__=='__main__':main()
