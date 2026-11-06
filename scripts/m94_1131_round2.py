"""Second round frozen after the first round's measured rejection anatomy."""
from m94_1131_round2_models import *
# Import after the owned namespace extension so source/census use these rules.
from m94_1131_engine import *
from m94_1131_literal import verify_mask,literal_encode
from m94_1131_stage1 import corpus_paths
PERSONAS2=['siphonophore nectophore synchrony recorder','medieval codex quaternion collation conservator']
DESCRIPTIONS2={
'EDGE_ROTORS':('NEW_COMPLETE_RULE','27unequal homophone rotors; after emitting letter a, its rotor advances1and every other rotor advances by a quadratic function of(a,previous,j). The previous source letter is part of the update.','Context-dependent decks/IM16AC3, cyclic homophony and coupled rotors are prior. This source-transparent27phase readout with dense predecessor-dependent increments is a new exact normalized rule. It is not M93fixed per-letter whole-deck motion or LETTER_TICKsingleclock.'),
'WORD_ERASE':('NEW_COMPLETE_RULE','Homophone rotors advance by a rolling polynomial word hash. A space erases all rotor phases and the hash, giving a deterministic finite word-reset codec.','Word-age/homophone resets are prior. This complete hash-controlled multi-rotor readout with a many-to-one erasure transition differs from every invertible deck/right-action class in NOVELTY1131.'),
'LIFT_TC166':('NEW_COMPLETE_RULE','Lift MATCH_TC to two parity sheets: colour=(a+(k+1)*sheet)mod27, then sheet xor=(a mod2). Emit only the83vertex coordinate, hiding the sheet.','166state representability examples and visible TC are prior. This exact reversible per-letter166state lift with noninjective readout is new locally; it has no persistent83card deck and no cumulative-ring register.'),
'SINGLETON_CLOCK':('EXTENSION_OR_ALIAS','Allow singleton homophone groups; allocate56extra slots by fixed English frequency. Tag=t+k*a. A singleton permits cross-body neighbouring-clock F.','Briefed by round1Ffailure. This is an explicit classic homophony extension; no abstract novelty or parameter-only credit.'),
'SINGLETON_WORD':('EXTENSION_OR_ALIAS','Singleton-permitting groups with WORD_PRISMword winding.','Briefed by round1flatness. Exact allocation extension, no new-mechanism credit.'),
'SINGLETON_VOWEL':('EXTENSION_OR_ALIAS','Singleton-permitting groups with VOWEL_PRISMtwo-register winding.','Briefed by round1flatness. Exact allocation extension, no new-mechanism credit.')}

def literal2(model,key,pt,n=83,A=27,switch=49):
 # Independent direct recurrence in the primary model's public finite domain.
 if model not in ROUND2:return literal_encode(model,key,pt,n,A,switch)
 k,u,v=key;ans=[]
 for b,row in enumerate(pt):
  rotations=[0]*A;prev=-1;word=0;vowel=0;hashword=0;vertex=sheet=0;cy=[]
  for t,a in enumerate(row):
   if model=='LIFT_TC166':
    vertex=dict(enumerate(tc_table(k,n,A)[(a+(k+1)*sheet)%A]))[vertex];z=vertex;sheet^=a%2
   else:
    ss=sizes(model,n,A);off=list(itertools.accumulate([0]+list(ss)))
    if model in ['EDGE_ROTORS','WORD_ERASE']:z=off[a]+rotations[a]
    else:
     h=t+k*a
     if model!='SINGLETON_CLOCK':h+=(1+a%3)*word
     if model=='SINGLETON_VOWEL':h+=(1+a%2)*vowel
     z=off[a]+h%ss[a]
    if model=='EDGE_ROTORS':rotations=[(rotations[j]+(1 if j==a else 1+(j+1)*(prev+1)+(a+1)*(a+1)+k*j))%ss[j] for j in range(A)]
    elif model=='WORD_ERASE':
     rotations[a]=(rotations[a]+1+(hashword%(ss[a]-1) if ss[a]>1 else 0))%ss[a];hashword=(37*hashword+a+1)%n
     if a==A-1:rotations=[0]*A;hashword=0
   name=z if t<switch else chart(b,k,n)[z];cy.append((u*name+v)%n)
   word+=a==A-1;vowel+=a in [0,4,8,14,20];prev=a
  ans.append(cy)
 return ans

def f2(model,k):
 if model=='SINGLETON_CLOCK':
  ss=sizes(model);a=next(i for i,m in enumerate(ss) if m==1);return dict(admits_F=True,clock=0,other_clock=1,source_words=[[a],[0,a]],site=sum(ss[:a]),proof='One singleton letter emits its unique site at both clocks, under any source history.')
 # Positive explicit words only; no hidden negative extrapolation.
 states=[(initial(model,k),())];outs=[]
 for t in range(3):
  layer={};nxt=[]
  for s,w in states:
   for a in range(27):
    z,ns=step(model,k,s,a,t);layer.setdefault(z,w+(a,))
    if t<2:nxt.append((ns,w+(a,)))
  outs.append(layer)
  if t:
   common=set(outs[t-1])&set(layer)
   if common:
    z=min(common);return dict(admits_F=True,clock=t-1,other_clock=t,source_words=[list(outs[t-1][z]),list(layer[z])],site=z)
  states=nxt
 return dict(admits_F=None,status='UNRESOLVED_F')

def main():
 clock('stage1_round2_before');old=read(R/'PROPOSALS1131.json');assert old['round2_required'] and not old['admitted']
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted(p for p in (ROOT/'notes').glob('*MARATHON*') if p.name!='MARATHON94_20261106.md')];texts={str(p):p.read_text() for p in paths};stems=['siphonophore','nectophore','quaternion collation']
 hits={s:[p for p,t in texts.items() if re.search(s,t,re.I)] for s in stems};assert not any(hits.values()),hits
 write(R/'PERSONAS_ROUND2_1131.json',dict(personas=PERSONAS2,prior_hits=hits,round1_briefing=[dict(id=r['id'],first_failures=r['first_failures']) for r in old['rows']],responses='Keep true copied-source transport, remove the artificial minimum-two-slot F obstruction, and try state erasure/hidden-sheet dynamics rather than M93whole-deck recipes.'))
 plan=[]
 for j,m in enumerate(ROUND2):
  novelty,mechanism,prior=DESCRIPTIONS2[m]
  plan.append(dict(id=m,index=12+j,round=2,persona=PERSONAS2[j%2],novelty=novelty,mechanism=mechanism,nearest_prior=prior,copy_transport=transport(m),key_space=dict(mechanical_bits=2,naming_affine=6806,total_tuples=27224),consumer='M94_EXACT_CENSUS1131, all4mechanical*6806affine keys; source letter recovered from block/unique graph exit, state updated exactly.',mask_constructor='MASK1131 exact distinct natural five-gram domain with relevant full-state joins; no inherited builder.'))
 write(R/'ROUND2_PLAN1131.json',dict(before_calls=True,rows=plan,new_complete_rules=3,total_new_complete_rules=9,total_proposals=18,round1=pin(R/'PROPOSALS1131.json')))
 checkpoint('stage1 freeze round2 six proposals from two new personas')
 corpora=[p.read_text().strip()[:25000] for p in corpus_paths()];rows=old['rows']
 for j,row in enumerate(plan):
  m=row['id'];i=12+j;clock('stage1_round2_design_before',model=m);cases=[]
  for case,corpus in enumerate(corpora):
   seed=1131010000+100*i+case;attempts=[];chosen=None
   for k in range(4):
    pt,prov,ct=mask_construct(m,k,seed,corpus);attempts.append(dict(k=k,status=prov['status'],bridges=prov['bridges']))
    if pt is not None:chosen=(k,pt,prov,ct);break
   if chosen is None:cases.append(dict(case=case,seed=seed,status='MASK_FINITE_SOURCE_EMPTY',mechanical_attempts=attempts,exact_domain=True,first_failing_facts=['MASK1131:full-state natural bridge domain empty']));continue
   k,pt,prov,ct=chosen;lit=literal2(m,[k,1,0],pt);assert lit==ct
   checks=dict(mask49=[x==y for x,y in zip(lit[0][:49],lit[1][:49])]==MASK,all36_forks=all(lcp(lit[a],lit[b])==f for a,b,f in TREE),natural_windows=all(''.join(ALPH[a] for a in pt[z['body']][z['start']:z['start']+z['length']])==corpus[z['offset']:z['offset']+z['length']] for z in prov['windows']))
   assert all(checks.values());ms,hits=measures(ct,COPIES);inv=invariant_checks(ms);f=f2(m,k)
   if f['admits_F']:
    test=literal2(m,[k,1,0],f['source_words']);assert test[0][-1]==test[1][-1]
   finals=dict(no_doubles=ms['doubles']==0,flat=ms['pearson']<=180 and ms['max_count']<=35);bad=[x for x,v in inv.items() if not v]
   status='REJECT_INVARIANT' if bad else 'REJECT_UNARY_F' if f['admits_F'] is not True else 'REJECT_NO_DOUBLE_FLAT' if not all(finals.values()) else 'PASS'
   artifact=G/f'answers/development_{m}_{case}.json';write(artifact,dict(model=m,seed=seed,key=[k,1,0],plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,hits=hits,mask_literal=checks))
   cases.append(dict(case=case,seed=seed,status=status,key=[k,1,0],mask='WITNESS',mask_literal=checks,mechanical_attempts=attempts,metrics=ms,invariant_checks=inv,F=f,final_checks=finals,first_failing_facts=bad if bad else ['UNARY_SCREEN1100:F'] if f['admits_F'] is not True else [x for x,v in finals.items() if not v],artifact=pin(artifact)))
  row.update(cases=cases,admitted=all(c['status']=='PASS' for c in cases));row['status']='ADMITTED' if row['admitted'] else 'REJECTED';row['first_failures']=sorted({f for c in cases for f in c['first_failing_facts']});rows.append(row)
  write(R/'PROPOSALS1131.json',dict(rows=rows,count=len(rows),new_complete_rules=9,admitted=[r['id'] for r in rows if r['admitted']],Eye_imports=0));print('ROUND2',m,row['status'],row['first_failures'],flush=True)
 admitted=[r['id'] for r in rows if r['admitted']][:5]
 write(R/'PROPOSALS1131.json',dict(rows=rows,count=18,new_complete_rules=9,admitted=admitted,round1_complete=True,round2_complete=True,verdict='ADMITTED' if admitted else 'MARATHON94_NONE',Eye_imports=0,mask_empty_scope='Empty finite natural full-state-join domains exclude only that source admission law, not arbitrary plaintext or general TC.'))
 clock('stage1_complete',proposals=18,admitted=admitted);checkpoint('stage1 round2 exact masks ordered admission completed')
if __name__=='__main__':main()
