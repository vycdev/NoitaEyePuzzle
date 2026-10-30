"""Independent physical position scatter; no production update/gather calls."""
from common741 import *
from second739 import inverse,verify as reference_verify

def codec(k,w,decode=False,trace=False):
 n=k['n'];A=k['A'];pos=inverse(k['deck']);lm=k['letter_map'];im=inverse(lm);h=0;debt=list(range(n));out=[];hist=[];backs=[inverse(p) for p in k['P']];chartbacks=[inverse(p) for p in k['charts']]
 for x in w:
  a=chartbacks[h][pos[x]] if decode else lm[x];assert 0<=a<A
  if trace:hist.append(dict(D=inverse(pos),a=a,h=h))
  out.append(im[a] if decode else pos.index(k['charts'][h][a]))
  # debt stores inverse Q; inverse(Q P_a)=inverse(P_a) inverse(Q).
  b=backs[a];debt=[b[v] for v in debt]
  if a<k['m']:
   pos=[debt[(site-32)%n] for site in pos];debt=list(range(n));h=0
  else:
   pos=[(site-32)%n for site in pos];h=(h+k['residues'][a])%k['k']
 return hist if trace else out

def verify(p):
 if p['key'].get('kind')!='FRAME741':return reference_verify(p)
 for w,s in zip(p['pt'],p['S']):assert codec(p['key'],w)==s and codec(p['key'],s,True)==w,(p['id'],p['trial'])
 return sum(map(len,p['pt']))

def independent_split(p,parent=None):
 q=parent or p;k=q['key'];states=[codec(k,w,trace=True) for w in q['pt']] if k.get('kind')=='FRAME741' else None
 if states is None:
  # Independent739 cage trace by repeated-prefix physical scatter; reference controls only need temporal close split, no merged proxy.
  if k.get('kind')=='CAGE':
   from second739 import codec as oldcodec
   raise AssertionError('saved739 independent split is supplied by its explicit saved audit')
  # For K0 use separate physical permutation inverse actions and no-delay codec state.
  states=[]
  for w in q['pt']:
   pos=inverse(k['deck']);h=[];pending=[-1]*k['d']
   for a in w:
    h.append(dict(D=inverse(pos),a=a));old=pending[0] if k['d'] else a;back=inverse(k['S'] if old<0 else k['actions'][old]);pos=[back[v] for v in pos];pending=(pending[1:]+[a]) if k['d'] else []
   states.append(h)
 cats={c:[0]*64 for c in ('neither_closed','one_closed','both_closed_merged','both_closed_distinct')};m=k.get('m',1)
 for i,j in itertools.combinations(range(9),2):
  first=next((t for t,(a,b) in enumerate(zip(p['S'][i],p['S'][j])) if a!=b),min(len(p['S'][i]),len(p['S'][j])))
  if not 0<first<min(len(p['S'][i]),len(p['S'][j])):continue
  for lag in range(1,65):
   t=first+lag
   if t>=min(len(p['S'][i]),len(p['S'][j])):break
   if p['S'][i][t]!=p['S'][j][t]:continue
   ci=any(z['a']<m for z in states[i][first:t]);cj=any(z['a']<m for z in states[j][first:t]);cat='neither_closed' if not ci and not cj else 'one_closed' if ci!=cj else 'both_closed_merged' if states[i][t]['D']==states[j][t]['D'] else 'both_closed_distinct';cats[cat][lag-1]+=1
 return cats
