"""Ordered exact-mask admission and new-persona puzzle proposals."""
from m94_1131_engine import *
from m94_1131_literal import verify_mask,literal_encode
DESCRIPTIONS={
'WORD_PRISM':('Partition83glyph sites into27unequal source-letter homophone cycles. Phase is t+(1+a mod3)*word_count+k*a. Word count advances only on space. Dense independent public body charts apply after49.','Cyclic homophones, WORDAGE1054 and IM16-CW are prior. This complete mixed-size block readout with letter-dependent word-winding, source-transparent inverse and post49 independent charts is new locally; there is no accumulated83ring coordinate or moving whole deck.'),
'VOWEL_PRISM':('Add a second winding: phase=t+(1+a mod3)*word_count+(1+a mod2)*vowel_count+k*a in the current letter block. The two counters reset per body.','Frequency homophones and context counters are prior. Two independent word/vowel windings in unequal disjoint output cycles produce a different finite torus readout, rather than a parameter of the old83ring-step/LETTER_TICK rules.'),
'CHANGE_PRISM':('Use phase=t+(1+a mod3)*number_of_source_changes+k*a within the current unequal homophone block. One common preceding letter synchronizes the change-counter difference on each copy.','Run/event clocks are prior. The exact change-boundary register coupled to source-transparent unequal cycles has a new inverse and a separately stated one-character copy premise; it is not a renamed whole-deck action.'),
'PAIR_SPECTRUM':('Use a three-slot letter block (five for space) at tag=t+(previous+1)*(a+1)+(previous+1)^2+k*a modulo that block size. Only one preceding source letter is stored.','QROW nonlinear previous-letter feedback and IM16atlases are prior. Here a finite predecessor polynomial selects an observable homophone, with no running83output or card permutation. New complete local recipe, not a new finite-memory family.'),
'MATCH_TC':('The emitted state is one83vertex graph location. Each letter selects one of27edge-disjoint derangement permutations obtained by exact bipartite matching under quadratic necklace priorities. Emission follows that edge.','Latin squares, public permutation automata and TC are prior. Exact edge-disjoint matching-priority synthesis and the visible-state finite consumer differ from M93deck[a]/whole-deck pulls and the sparse KTIER actions. This is a new normalized finite rule, not a new TC concept.'),
'LAG_MATCH_TC':('The graph transition colour is (a+previous+1)mod27 in MATCH_TC. State is the current visible vertex plus the last source letter. Each row still has27distinct nonloop exits.','Delayed actions and previous-letter contexts are prior. This immediate source-transparent Latin edge-colour addition changes every action and copy premise; it is a distinct two-component transducer, not a deferred M93deck update.'),
'CLOCK_TRIADS':('Three clock-cycled homophones per letter and five for space; phase=t+k*a. Public independent body charts after49.','Classic periodic homophony and clock-selected banks: explicit extension. Full finite decoder and exact mask constructor are new engineering only.'),
'FREQ_CLOCK':('83slots apportioned by fixed English frequency constants with at least2per letter; clock phase=t+k*a. Public body charts after49.','Frequency homophony and multialphabet clocks: explicit extension, no mechanism-new credit.'),
'SQRT_CLOCK':('Same periodic groups, with square-root frequency allocation to avoid starving rare letters.','An allocation variant of classic periodic homophony; extension only.'),
'RUN_CYCLE':('At a new letter initialize its homophone tag to t+k*a; on immediate repetition increment the previous tag.','Exact normalization gives CLOCK_TRIADS by induction; alias/extension, no new cipher coverage.'),
'CONTEXT_CUT':('A repeated letter uses tag0; a new letter uses tag1+(previous+1+k)mod(m_a-1). Three slots per letter, five for space.','Known stationary predecessor homophony (849) and previous-letter banks. This fixed finite rule is an extension; triples may create doubles and are measured.'),
'POSITION_BEND':('Use triangular clock tag=t(t+1)/2+k*a in frequency-apportioned letter blocks.','Nonlinear public clocks and periodic homophony are prior; extension. Nonzero-offset transport has no universal constant-map theorem and must pass the screen.')}

def corpus_paths():
 out=[]
 for bid in [11,84]:
  choices=[ROOT/f'generated/m91w1117/books/TRAIN{bid}.txt',ROOT.with_name('NoitaEyePuzzle-lane3')/f'generated/m93_1126/books/TRAIN{bid}.txt',ROOT.with_name('NoitaEyePuzzle-lane3')/f'generated/m91w1117/books/TRAIN{bid}.txt']
  p=next((p for p in choices if p.exists()),None)
  if p is None:raise FileNotFoundError('Known development TRAIN'+str(bid)+' missing from permitted exact copies')
  out.append(p)
 return out

def plan():
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted(p for p in (ROOT/'notes').glob('*MARATHON*') if p.name!='MARATHON94_20261106.md')]
 texts={str(p.relative_to(ROOT)):p.read_text() for p in paths}
 stems=['paleomagnet','odontochron','rheomet','myrmecoch']
 hits={s:[p for p,t in texts.items() if re.search(s,t,re.I)] for s in stems};assert not any(hits.values()),hits
 write(R/'PERSONAS1131.json',dict(personas=PERSONAS,stems=stems,prior_hits=hits,files=[pin(p) for p in paths],single_executor_perspectives=True))
 rows=[]
 for i,m in enumerate(MODELS):
  mechanism,prior=DESCRIPTIONS[m]
  rows.append(dict(id=m,index=i,round=1,persona=PERSONAS[i%4],novelty='NEW_COMPLETE_RULE' if m in NEW else 'EXTENSION_OR_ALIAS',mechanism=mechanism,nearest_prior=prior,copy_transport=transport(m),key_space=dict(mechanical='k=0..3 (2bits)',naming='sigma(x)=u*x+v mod83,u1..82,v0..82 (6806,12.732591bits)',total_tuples=27224,total_bits=math.log2(27224),hidden_source_names='A27 fixed order, no fitted letter naming',public_body_charts='Eight fixed seeded permutations per k after49; explicitly paid model assumption, not fitted.'),consumer='M94_EXACT_CENSUS1131, scripts/m94_1131_engine.py census: every declared key, deterministic nine-body inverse. Caps are CAPPED, completed empty is finite-class exclusion only.',mask_constructor='scripts/m94_1131_source.py mask_construct: exact exhaustive distinct natural five-gram domain; model-specific full-state continuation equivalence; independent literal checker. All source joins disclosed.',separation='No persistent83card deck, cumulative83ring codebook, KTIER sparse action fit, LETTER_TICK single extra tick, or old text menu. The homophonic recipes are small finite phase/word/context registers; the TC recipes emit one graph state.'))
 write(R/'PROPOSAL_PLAN1131.json',dict(rows=rows,count=12,new_complete_rules=6,round2_required_if_no_admission=True,admit_at_most=5,order=MODELS,development='Two reused known training corpora; first25000normalized characters. Engineering admission only, no freshness/gate credit.',base_seeds='1131010000+100*d+case',all4mechanical_keys_for_mask_witness=True,ordering=['MASK1131','labelling-invariant1054','UNARY_SCREEN1100','certified core applicability','no doubles and near-flat']))
 (R/'CLASS_INVERSION1131.md').write_text('''# Class inversion, before catalogues

For homophonic designs, every site belongs to exactly one named source-letter block. Undo the affine glyph naming and the known body chart, identify that block, and check its required phase from the decoded prefix. This gives exactly one source letter or rejects. Word/vowel/change registers are updated from that recovered letter. For MATCH_TC, each vertex has27distinct outgoing destinations under the27public letter colours; LAG_MATCH_TC permutes these colours by the previously recovered letter. Each is likewise uniquely invertible under a full supplied key. Bodies reset independently. Thus enumerating four k,82u and83v exhausts exactly27224declared parameter tuples; equivalent tuples are retained, not quotiented. It covers affine naming only, never83!arbitrary labels.

The six new design claims concern their complete transition/readout rule, with inherited homophony, counters, Latin matching and finite memory credited. WORD_PRISM/VOWEL_PRISM/CHANGE_PRISM are leading-family finite register/homophone-source hypotheses. They use public body charts after49 as a declared extra assumption. Other homophony variants are explicit extensions and RUN_CYCLE is an exact alias. The two TC machines have small exposed vertex state, unlike a whole moving deck, so a repeated source path need not preserve its equality pattern. That distinction is tested rather than assumed. No detector hit is promoted to equal plaintext for core pruning.

MASK1131 is exact over each declared finite natural bridge domain, not over all English prose. It independently constructs the shared opening/copy union, then exhausts distinct five-character windows at each gap. A witness has four differing outputs followed by equal output AND a complete relevant-state rejoin, so every later common continuation is equal. The independent literal checker verifies the whole mask and all36forks. An exhausted domain is a certificate at that fixed source/entering state and mechanical key only; it does not exclude arbitrary source strings. No source/key redraw based on language recovery is allowed.
''')
 (ROOT/'notes/MARATHON94_20261106.md').write_text((ROOT/'notes/MARATHON94_20261106.md').read_text()+'\nRound1 proposal/constructor/consumer protocol frozen before development calls:12proposals,6scoped new complete rules,4unused personas.\n')
 checkpoint('stage1 freeze twelve proposals exact constructors and class inversion')
 return rows

def main():
 clock('stage1_before');rows=plan();build_detectors();corpora=[p.read_text().strip()[:25000] for p in corpus_paths()]
 write(R/'DEVELOPMENT_SOURCES1131.json',dict(books=[dict(source=pin(p),characters_used=len(c)) for p,c in zip(corpus_paths(),corpora)],fresh=False,owner_gate_credit=0))
 core=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');loops=[f for f in core['union_facts'] if f['edge'][0]==f['edge'][1]]
 write(R/'CORE_APPLICABILITY1131.json',dict(facts=241,certificates=26,loops=len(loops),inventory=pin(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json'),applies='Physical nonloop equality/inequality observations remain facts. Old cumulative-ring chart/step/reset equations do not apply to these finite-state readouts. No old UNSAT verdict is transferred and no joint feasibility is inferred from individual facts.',joint_core_gate='All nine chronological bodies require the fresh whole census, behind power and FREEZE1131.'))
 results=[]
 for i,row in enumerate(rows):
  m=row['id'];clock('stage1_design_before',model=m);cases=[]
  for case,corpus in enumerate(corpora):
   seed=1131010000+100*i+case;attempts=[];chosen=None
   for k in range(4):
    pt,prov,ct=mask_construct(m,k,seed,corpus);attempts.append(dict(k=k,status=prov['status'],bridges=prov['bridges']))
    if pt is not None:
     literal=verify_mask(m,k,pt,prov,corpus);assert all(literal.values());chosen=(k,pt,prov,ct,literal);break
   if chosen is None:
    cases.append(dict(case=case,seed=seed,status='MASK_FINITE_SOURCE_EMPTY',mechanical_attempts=attempts,exact_domain=True));continue
   k,pt,prov,ct,literal=chosen;ms,hits=measures(ct,COPIES);inv=invariant_checks(ms)
   f=F_screen(m,k);fcheck=None
   if f['admits_F'] is True and 'source_words' in f:
    words=f['source_words'];out=literal_encode(m,[k,1,0],words);fcheck=out[0][-1]==out[1][-1];assert fcheck
   no_double=ms['doubles']==0;flat=ms['pearson']<=180 and ms['max_count']<=35
   artifact=G/f'answers/development_{m}_{case}.json';write(artifact,dict(model=m,case=case,seed=seed,key=[k,1,0],plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,hits=hits,mask_literal=literal))
   fail_mask=False;invfail=[x for x,v in inv.items() if not v]
   first='REJECT_INVARIANT' if invfail else 'REJECT_UNARY_F' if f['admits_F'] is not True else 'REJECT_NO_DOUBLE_FLAT' if not no_double or not flat else 'PASS'
   cases.append(dict(case=case,seed=seed,status=first,key=[k,1,0],mask='WITNESS',mask_literal=literal,mechanical_attempts=attempts,metrics=ms,invariant_checks=inv,F=f,F_literal=fcheck,final_checks=dict(no_doubles=no_double,flat=flat),first_failing_facts=invfail if invfail else ['UNARY_SCREEN1100:F'] if f['admits_F'] is not True else [x for x,v in dict(no_doubles=no_double,flat=flat).items() if not v],artifact=pin(artifact)))
  row['cases']=cases;row['admitted']=all(c['status']=='PASS' for c in cases);row['status']='ADMITTED' if row['admitted'] else 'REJECTED';row['first_failures']=sorted({f for c in cases for f in c.get('first_failing_facts',[c['status']])})
  results.append(row);write(R/'PROPOSALS1131.json',dict(rows=results,count=len(results),admitted=[r['id'] for r in results if r['admitted']],Eye_imports=0))
  print('SCREEN',m,row['status'],row['first_failures'],flush=True);clock('stage1_design_complete',model=m,status=row['status'])
 admitted=[r['id'] for r in results if r['admitted']][:5]
 for row in results:
  if row['admitted'] and row['id'] not in admitted:row.update(admitted=False,status='DEFER_ADMISSION_CAP')
 write(R/'PROPOSALS1131.json',dict(rows=results,count=len(results),new_complete_rules=6,admitted=admitted,round1_complete=True,round2_required=not bool(admitted),Eye_imports=0))
 clock('stage1_round1_complete',proposals=12,admitted=admitted);checkpoint('stage1 round1 exact masks ordered screens and rejection anatomy')
if __name__=='__main__':main()
