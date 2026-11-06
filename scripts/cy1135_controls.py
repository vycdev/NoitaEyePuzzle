"""Reduced exhaustive forward-word and full affine key-set controls."""
from cy1135_engine import *
def main():
 clock('grammar_consumer_controls_before');build();rows=[]
 (R/'CONSUMER_SOUNDNESS1135.md').write_text('''# Consumer soundness, before qualification

At each clock DECKhas distinct emissions D[B[a]]andFINITEhas distinct q+B[a]. Therefore a fixed observed physical slot has at most one source letter. A missing cell needs both parity actions, not all27letters: a legal representative of each parity realizes the same successor. The native prefix trie contains every parity history and stores its entire reader inverse, so exact DFS decides partial ordered cores. It enumerates every unit multiplier and offset. An observed ninth cell is checked before a depth9leaf accepts. Full packet inversion resets each body and undoes its body chart after49. No plaintext source restriction or language pruning enters legality. Exhaustive reduced checks below compare the entire returned key set with literal forward source-word enumeration; full supplied-key checks compare Python pull, C++pull and independent original-card push implementations. F positives have literal source witnesses. A negative shallow Fsearch is UNKNOWN, except public-clock mask0has the pinned exact1100bank-separation theorem.
''')
 for i in range(12):
  family=['FINITE','DECK'][i%2];n=7;A=2;mask=i%4;H=3;rng=random.Random(1135020000+i);key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(H)]];ct=literal(family,mask,key,pt,n,A)[0]
  if i%3==0:ct[i%H]=-1
  if i%4==0:ct[(i+1)%H]=rng.randrange(n)
  found,_=prefix_keys(family,mask,ct,n,A);expected=[];witnesses={}
  for u in range(1,n):
   if math.gcd(u,n)>1:continue
   for v in range(n):
    for word in itertools.product(range(A),repeat=H):
     cy=literal(family,mask,[u,v],[word],n,A)[0]
     assert cy==native_encode(family,mask,[u,v],[list(word)],n,A)[0]
     if all(g<0 or cy[t]==g for t,g in enumerate(ct)):expected.append([u,v]);witnesses[u,v]=word;break
  assert found==expected,(i,found,expected)
  rows.append(dict(case=i,family=family,n=n,A=A,mask=mask,ct=ct,keys=len(found),complete_key_set_agrees=True))
 faults=[]
 for i,family in enumerate(['FINITE','DECK']):
  premise=dict(family=family,n=7,A=2,mask=3,proof='B={0,3}. EachRorTRTimage ofB lies outsideB(DECK); scalaradvancesare+1,+2or-1andtranslateBdisjointly(FINITE). Thus injective naming forbids an adjacent identical glyph.')
  write(R/f'GRAMMAR_FAULT_PREMISE_{i}1135.json',premise)
  # n7hasB+2={2,5},B-1={6,2},also disjoint.
  found,_=prefix_keys(family,3,[2,2],7,2);assert not found
  for u in range(1,7):
   for v in range(7):
    for word in itertools.product(range(2),repeat=2):
     cy=literal(family,3,[u,v],[word],7,2)[0];assert cy[0]!=cy[1]
  faults.append(dict(premise=premise,native_empty=True,independent_all_key_word_exhaustion=True))
 full=[]
 for i in range(4):
  family=['FINITE','DECK'][i%2];rng=random.Random(1135021000+i);mask=rng.randrange(1<<14);key=[rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=literal(family,mask,key,pt);assert ct==native_encode(family,mask,key,pt)==encode(family,mask,key,pt);assert inverse(family,mask,key,ct)==pt
  rec,sol=census(family,mask,ct,f'control_full_{i}');assert rec['status']=='COMPLETE' and any(s['key']==key and s['plaintext']==pt for s in sol)
  for s in sol:assert literal(family,mask,s['key'],s['plaintext'])==ct
  write(G/f'answers/control_full_{i}.json',dict(seed=1135021000+i,family=family,mask=mask,key=key,plaintext=pt,ciphertext=ct))
  full.append(dict(seed=1135021000+i,family=family,mask=mask,characters=1027,true_key_retained=True,returned_keys=len(sol),independent_reencryption=True,call=rec))
 # Exhaustive Fsetcheck at all clocks0..3on n7/A2, no approximate negative.
 fs=[]
 for family in ['FINITE','DECK']:
  for mask in range(4):
   banks=[set() for _ in range(4)]
   for word in itertools.product(range(2),repeat=4):
    cy=literal(family,mask,[1,0],[word],7,2)[0]
    for t,g in enumerate(cy):banks[t].add(g)
   exists=any(a&b for a,b in zip(banks,banks[1:]));w=F_witness(family,mask,7,2,horizon=4);assert bool(w)==exists
   fs.append(dict(family=family,mask=mask,exact4clock_F=exists,witness=w))
 write(R/'GRAMMAR_CONSUMER_CONTROLS1135.json',dict(status='PASS',reduced=rows,disagreements=0,faults=faults,full=full,Fchecks=fs,Eye_reads=0))
 write(R/'DISCLOSURES1135.json',dict(items=[dict(stage='nativebuildsmoke',issue='One direct9cellprefixsmokecallwasmadeaftergrammarfreeze,butbeforethenativeconsumer-specificreducedqualification.Itreturnedemptyandreceivednoadmissionornegativecoveragecredit.',repair='Thisfresh12caseexhaustivequalificationandtwoprovedfaultsprecedeallproductiongrammarscreening.Productionrepeatsallcallsfromthefrozenmemberinventory.')],Eye_imports=0))
 clock('grammar_consumer_controls_complete',reduced=12,full=4);checkpoint('stage2 native consumer soundness reduced complete sets and impossible faults')
if __name__=='__main__':main()
