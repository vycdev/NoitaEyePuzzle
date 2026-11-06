"""Round2: preserve source-copy transport while addressing round1 anatomy."""
from m94_1131_models import *
ROUND2=['EDGE_ROTORS','WORD_ERASE','LIFT_TC166','SINGLETON_CLOCK','SINGLETON_WORD','SINGLETON_VOWEL']
NEW2=set(ROUND2[:3])
_base_sizes=sizes;_base_initial=initial;_base_step=step;_base_relevant=relevant;_base_transport=transport
@lru_cache(None)
def sizes(model,n=83,A=27):
 if model in ['SINGLETON_CLOCK','SINGLETON_WORD','SINGLETON_VOWEL','EDGE_ROTORS','WORD_ERASE'] and n==83:
  out=[1]*A;ideal=[(n-A)*w/sum(WEIGHTS) for w in WEIGHTS];base=list(map(int,ideal));out=[a+b for a,b in zip(out,base)]
  for i in sorted(range(A),key=lambda i:(-(ideal[i]-base[i]),i))[:n-sum(out)]:out[i]+=1
  return tuple(out)
 return _base_sizes(model,n,A)
def initial(model,k,n=83,A=27):
 if model in ['EDGE_ROTORS','WORD_ERASE']:return (tuple([0]*A),-1,0)
 if model=='LIFT_TC166':return (0,0)
 return _base_initial(model,k,n,A)
def step(model,k,state,a,t,n=83,A=27):
 if model=='LIFT_TC166':
  q,h=state;z=tc_table(k,n,A)[(a+(k+1)*h)%A][q]
  return z,(z,h^(a%2))
 if model in ['EDGE_ROTORS','WORD_ERASE']:
  r,prev,h=state;ss=sizes(model,n,A);z=sum(ss[:a])+r[a]
  if model=='EDGE_ROTORS':nr=tuple((r[j]+(1 if j==a else 1+((j+1)*(prev+1)+(a+1)**2+k*j)))%ss[j] for j in range(A));nh=0
  else:
   nr=list(r);nr[a]=(nr[a]+1+(h%(ss[a]-1) if ss[a]>1 else 0))%ss[a];nh=(37*h+a+1)%n
   if a==A-1:nr=[0]*A;nh=0
   nr=tuple(nr)
  return z,(nr,a,nh)
 if model.startswith('SINGLETON_'):
  q,prev,last,w,v,c=state;ss=sizes(model,n,A);m=ss[a]
  tag=t+k*a
  if model in ['SINGLETON_WORD','SINGLETON_VOWEL']:tag+=(1+a%3)*w
  if model=='SINGLETON_VOWEL':tag+=(1+a%2)*v
  z=sum(ss[:a])+tag%m
  return z,(z,a,tag%m,w+(a==A-1),v+(a in [0,4,8,14,20]),c+(prev>=0 and prev!=a))
 return _base_step(model,k,state,a,t,n,A)
def relevant(model,state):
 if model in ['EDGE_ROTORS','WORD_ERASE','LIFT_TC166']:return state
 if model=='SINGLETON_CLOCK':return ()
 if model=='SINGLETON_WORD':return (state[3],)
 if model=='SINGLETON_VOWEL':return (state[3],state[4])
 return _base_relevant(model,state)
def transport(model):
 if model=='EDGE_ROTORS':return 'With the previous source letter shared, each common letter adds the same context-dependent increment to each of27rotors. Their entering phase differences stay constant; a per-letter cycle rotation followed by the body-chart composition maps every copied output, at any clock offset. Public action depends on the previous letter, so it is outside M93fixed per-letter whole-deck actions.'
 if model=='WORD_ERASE':return 'At a space, all homophone rotors and the rolling word hash are erased. A copied word after a common space therefore has identical raw emissions, transported by the two public body charts. Partial-word copies need a separate literal pattern witness. Erasure is noninvertible state dynamics, unlike M93permutation updates.'
 if model=='LIFT_TC166':return 'Letter permutations act on166states (vertex plus hidden parity sheet), with83glyph readout. A repeated word does not automatically preserve the projected equality pattern; the1054copy screen and literal finite arrow consistency decide admission.'
 if model.startswith('SINGLETON_'):return _base_transport({'SINGLETON_CLOCK':'FREQ_CLOCK','SINGLETON_WORD':'WORD_PRISM','SINGLETON_VOWEL':'VOWEL_PRISM'}[model])
 return _base_transport(model)

# Patch only the namespace of our owned model functions. Existing round1
# formulas are unchanged; round1 replay is mandatory at closeout.
import m94_1131_models as _base
for name in ['sizes','initial','step','relevant','transport']:setattr(_base,name,globals()[name])
