"""Separate literal parity-word enumeration for local multi-card death certificates."""
from mc1109_models import *

def equality_code(v):
 return tuple(pattern(v))

def literal_partitions(m,times):
 # Direct physical deck arrays for every short action word. No production
 # tuple recurrence, bitsets, matching or factorization is called here.
 last=max(times);present=set();tuples=0;words=0
 for word in itertools.product(range(2),repeat=last):
  cards=list(range(m['n']));choices=[]
  for t in range(last+1):
   if t in times:choices.append([cards[m['bank'][a]]for a in range(m['A'])if t==last or a%2==word[t]])
   if t<last:
    old=cards;cards=[]
    for site in range(m['n']):cards.append(old[m['actions'][word[t]][site]])
  for v in itertools.product(*choices):present.add(equality_code(v));tuples+=1
  words+=1
 return dict(partitions=sorted(present),parity_words=words,rank_tuples=tuples)

def certify_death(m,packet,verdict):
 # A local equality-pattern obstruction is invariant under every entering
 # permutation. Absence in this exact finite local census certifies every
 # earlier common history and every initial glyph naming simultaneously.
 b=verdict['body'];t=verdict['clock'];row=packet[b];memo={}
 for span in range(1,min(8,len(row)-t)):
  for k in [2,3]:
   for middle in ([None]if k==2 else range(1,span)):
    times=[0,span]if k==2 else[0,middle,span];glyphs=[row[t+d]for d in times];code=equality_code(glyphs)
    if len(set(glyphs))==len(glyphs):continue
    z=literal_partitions(m,times);memo[str(times)]=z
    if code not in z['partitions']:
     return dict(status='CERTIFIED_EMPTY',kind='Absent equality partition under all local common words; entering permutation invariant',family=m['family'],key=m['key'],facts=[[b,t+d,row[t+d]]for d in times],local_times=times,observed_partition=list(code),finite_census=z,all_initial_glyph_namings=True,all_prior_histories=True,enumeration='Literal physical card array for each parity word; all compatible read ranks at observed times')
 raise RuntimeError(('NO_SHORT_LOCAL_CERTIFICATE_REQUIRES_FULL_INDEPENDENT_CHECK',m['name'],verdict))
