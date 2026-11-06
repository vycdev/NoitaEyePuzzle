"""Independent literal card-position checks for the new puzzle consumer."""
from m93_1126_engine import *
def literal(kind,key,ct,n=83,A=27):
 # Independent push simulation: track the physical position of each glyph.
 # Production tracks the face at each site, so inverse maps are built here.
 k,u,v=key;pull=actions(kind,k,n,A);push=[]
 for U in pull:
  Q=[0]*n
  for dst,src in enumerate(U):Q[src]=dst
  push.append(Q)
 texts=[]
 for row in ct:
  pos=[0]*n
  for site in range(n):pos[(u*site+v)%n]=site
  text=[]
  for g in row:
   a=pos[g]
   if a>=A:return None
   text.append(a);pos=[push[a][s]for s in pos]
  texts.append(text)
 return texts

def literal_encode(kind,key,pt,n=83,A=27):
 k,u,v=key;pull=actions(kind,k,n,A);push=[]
 for U in pull:
  Q=[0]*n
  for dst,src in enumerate(U):Q[src]=dst
  push.append(Q)
 out=[]
 for row in pt:
  pos=[0]*n
  for site in range(n):pos[(u*site+v)%n]=site
  cy=[]
  for a in row:
   choices=[g for g in range(n)if pos[g]==a];assert len(choices)==1;cy+=choices;pos=[push[a][s]for s in pos]
  out.append(cy)
 return out

def keyset(obj):return {(tuple(w['key']),tuple(map(tuple,w['text'])))for w in obj['witnesses']}

def soundness():
 (R/'SOUNDNESS1126.md').write_text('''# SOUNDNESS1126 — before consumer controls

The class-inversion argument in CLASS_INVERSION1126 precedes every proposal screen. The complete native consumer loops over each k in0..3, each unit u modulo n and every additive v. It initializes the named deck sigma(x)=u*x+v and reads the unique letter a in0..A-1 at each observed glyph. No match rejects the key. Each public U_a is a bijective pull of all n cards; inverse lookup at distinct readers is exact. Each body resets identically. A COMPLETE result tests every paid key, counts every legal parameter tuple and emits its exact full text. Parameter tuples with identical texts remain counted, with no unproved key quotient. A time cap yields CAPPED and no exclusion or language-selection credit. The default prime83 full domain has27224keys; reduced prime5 has80keys. These are finite affine-naming designs, never arbitrary83!naming exclusions.

Independent literal controls track the position of each named card, build the inverse PUSH of every pull and emit/invert by physical site, without calling production encode/decode. Reduced exhaustive key enumeration compares every key and exact text. Full-size positive controls are fresh uniform-source puzzles, not known prose and not owner-gate credit. Every returned key must re-encrypt every position through the separate push simulation.

Fault premises are proved before calls. First, no adjacent glyph can repeat because U_a(reader-bank) is disjoint from the reader-bank. Second, PREFIX_FOLD has an invariant54-site active set, partitioned into two27-site banks B and R. Every action interchanges these banks and fixes the other29sites, so all bodies at the same clock use the same partition. Different bodies at neighbouring clocks cannot emit one common glyph under any injective naming. Four F faults impose exactly that impossible equality. Literal set checks of all108public actions establish the premise independently of the reachability screen and of the decoder.

The bitset reachability1100screen will additionally be checked against explicit source-word/deck enumeration in reduced models. Its existential F witnesses ignore the full opening tree. No marginal or individual-core test claims a joint whole-packet survivor. Only designs admitted in PROPOSALS1126 may progress to the stage3power pilot. No development replay or optional certificate qualification can rescue a failed1054admission, authorize Eye import or supply owner-gate credit.
''')

def main():
 clock('screen_consumer_checks_before');soundness();red=[];full=[];faults=[];reach=[]
 for i,m in enumerate(MODELS):
  clock('consumer_check_before',model=m);rng=random.Random(1126100000+i);n=5;A=2;key=[rng.randrange(4),rng.randrange(1,n),rng.randrange(n)]
  pt=[[rng.randrange(A)for _ in range(7)],[rng.randrange(A)for _ in range(8)]];ct=encode(m,key,pt,n,A)
  if i%3==1:ct[0][2]=ct[0][1]
  expected=set()
  for k in range(4):
   for u in range(1,n):
    for v in range(n):
     pp=literal(m,[k,u,v],ct,n,A)
     if pp is not None:expected.add(((k,u,v),tuple(map(tuple,pp))))
  o,callrec=census(m,ct,f'control_reduced_{m}',n,A,30);actual=keyset(o);good=o['status']=='COMPLETE'and actual==expected
  red.append(dict(model=m,n=n,A=A,seed=1126100000+i,all_keys=80,survivors=len(expected),native_keys=o['keys'],sets_equal=good,call=callrec));assert good,('FAILED_CONTROL_REDUCED',m)
  # Explicit source words and actual decks check1100F, no bitset DP reused.
  for k in range(4):
   initial=tuple(range(n));states={initial};origins=[]
   for t in range(5):
    origins.append({d[a]for d in states for a in range(A)})
    states={tuple(d[x]for x in actions(m,k,n,A)[a])for d in states for a in range(A)}
   ex=any(origins[t]&origins[t+1]for t in range(4));dp=unary(m,k,n,A)
   # All reduced machines either establish F by4or never do: directly check
   # the complete DP through49when no explicit witness appears by4.
   good=dp['admits_F']==ex
   reach.append(dict(model=m,key=k,explicit_horizon=5,explicit_F=ex,DP_F=dp['admits_F'],states_last=len(states),pass_=good));assert good,('FAILED_CONTROL_REACH',m,k)
  rng=random.Random(1126110000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(l)]for l in L];ct=encode(m,key,pt)
  assert literal_encode(m,key,pt)==ct and literal(m,key,ct)==pt
  o,callrec=census(m,ct,f'control_full_{m}',cap=30);found=any(w['key']==key and w['text']==pt for w in o['witnesses']);valid=all(literal_encode(m,w['key'],w['text'])==ct for w in o['witnesses'])
  good=o['status']=='COMPLETE'and found and valid
  artifact=G/f'answers/control_full_{m}.json';write(artifact,dict(seed=1126110000+i,model=m,key=key,plaintext=pt,ciphertext=ct))
  full.append(dict(model=m,seed=1126110000+i,keys=o['keys'],status=o['status'],true_key_kept=found,independent_all_keys_reencrypt=valid,characters_per_key=1027,call=callrec,artifact=pin(artifact),pass_=good));assert good,('FAILED_CONTROL_FULL',m)
  if i<4:
   bad=copy.deepcopy(ct);bad[0][3]=bad[0][2]
   premise=all(not(set(U[:27])&set(range(27)))for k in range(4)for U in actions(m,k))
   assert premise
   o,callrec=census(m,bad,f'fault_double_{m}',cap=30);good=o['status']=='COMPLETE'and o['keys']==0
   faults.append(dict(model=m,type='adjacent_double',premise='Every public action pulls the reader bank from its disjoint complement, independent all108action checks before solver.',premise_proved=premise,status=o['status'],keys=o['keys'],call=callrec,pass_=good));assert good,('FAILED_CONTROL_FAULT',m)
  write(R/'CONSUMER_CONTROLS1126.json',dict(status='RUNNING',reduced=red,full=full,proven_faults=faults,unary_reach_checks=reach))
 # Exact necessary F obstruction, with an independent invariant partition proof.
 B=set(range(27));S=set(range(27,54));outside=set(range(54,83));proof=[]
 for k in range(4):
  T=actions('PREFIX_FOLD',k);ok=all({U[x]for x in B}==S and{U[x]for x in S}==B and all(U[x]==x for x in outside)for U in T);assert ok
  proof.append(dict(key=k,all27actions_exchange_B_R_and_fix_outside=ok))
 for j,g in enumerate([0,1,17,82]):
  bad=[[g],[1 if g!=1 else 2,g]];o,rec=census('PREFIX_FOLD',bad,f'fault_F_{j}',cap=30);good=o['status']=='COMPLETE'and o['keys']==0;assert good
  faults.append(dict(model='PREFIX_FOLD',type='cross_body_neighbour_clock_equality',glyph=g,premise_proved_before_call=True,status=o['status'],keys=o['keys'],call=rec,pass_=good))
 write(R/'UNARY_CERTIFICATE1126.json',dict(status='CERTIFIED_EXCLUSION',model='PREFIX_FOLD',quantifiers='All4mechanical keys, allA27source strings, anysharedinjectiveglyphnaming, per-body reset and clock0in933framing.',partition=dict(B=sorted(B),R=sorted(S),fixed_outside=sorted(outside)),independent_set_proof=proof,observed_property_source=pin(ROOT/'results/unarydeath_1100_20261106/UNARY_SCREEN1100.json'),proof='Every action interchanges the two active banks. At clockt every output originates in B for event or R for oddt, independent of the source word. Adjacent clock banks are disjoint. Bodies at neighbouring clocks cannot share a glyph, contradicting committed F. Also only54of83origins can ever be read. No Eye packet import.',false_premise_faults=4))
 write(R/'CONSUMER_CONTROLS1126.json',dict(status='PASS',reduced=red,full=full,proven_faults=faults,unary_reach_checks=reach,reduced_complete_sets=len(red),full_supplied_key=len(full),fault_count=len(faults),unary_explicit_checks=len(reach),owner_gate_credit=0,qualification='Optional engineering/certificate checks on rejected designs. No admission grade is changed.'))
 clock('screen_consumer_checks_complete',reduced=len(red),full=len(full),faults=len(faults));checkpoint('qualify runnable consumers and independent unary exclusion certificate')
if __name__=='__main__':main()
