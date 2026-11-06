"""Synthetic-only family definition and pricing for Noita clock-bank puzzles."""
from bs1094_campaign import *
ALL_PAIRS=list(itertools.combinations(range(27),2))
SIX=[tuple(x) for x in GAPS]
def member(pair):
 pair=tuple(pair);m=recipe('RESIST');gaps=[4 if a in pair else 3 for a in range(27)]
 m.update(name=f'BANK_{pair[0]:02d}_{pair[1]:02d}',bank=[sum(gaps[:a]) for a in range(27)],gap4_indices=list(pair));return m
def definition():
 clock('stage2_definition_before');members=[member(p) for p in ALL_PAIRS]
 # Canonical labels of the full ordered pre-switch public output word.
 sigs=[tuple(pattern([x for t in range(49) for x in sites(m,0,t)])) for m in members];assert len(set(sigs))==351
 for name,pair in zip(NAMES[:6],SIX):
  a=recipe(name);b=member(pair)
  for body in range(9):
   for t in range(136):assert sites(a,body,t)==sites(b,body,t)
 # Exhaust ALL8!free namings on reduced3rank/8site gap2,2,3analogues.
 reduced=[];words=[]
 for pair in itertools.combinations(range(3),2):
  gaps=[3 if a in pair else 2 for a in range(3)];bank=[sum(gaps[:a]) for a in range(3)]
  words.append([(x+t)%8 for t in range(5) for x in bank]);reduced.append(list(pair))
 checked=0;equiv=[]
 for i,w in enumerate(words):
  for j,z in enumerate(words):
   count=0
   for perm in itertools.permutations(range(8)):
    checked+=1
    if all(perm[a]==b for a,b in zip(w,z)):count+=1
   assert count==int(i==j);equiv.append(dict(i=i,j=j,namings=count))
 # Translation gauge: translate every output site, including conjugated tail charts.
 gauge_checks=0
 for m in members:
  w=[x for t in range(49) for x in sites(m,0,t)]
  for h in range(83):assert pattern(w)==pattern([(x+h)%83 for x in w]);gauge_checks+=1
 write(R/'FAMILY_DEFINITION1094.json',dict(member_count=351,unnormalized_coordinate_parameterizations=83*351,translation_gauge=83,normalized_member_quotient=1,ordered_gap_multiset=[3]*25+[4]*2,parameters=dict(n=83,A=27,bank0=0,clock='t mod83resetperbody',period=0,switch=49,chart_rule=members[0]['chart_rule'],source_order=ABC,body_fixed_set='B+49; determinedbybank,noindependentfixedsiteparameter'),members=members,canonical_preswitch_signatures_distinct=351,reduced=dict(n=8,A=3,switch=5,gap_multiset=[2,3,3],permutations_checked=checked,equivalence_counts=equiv),gauge_checks=gauge_checks,proof='Before49rank0visits0..48,soanysource-preservingphysicalrenamingbetweenbank0=0recipesfixeseachofthesesites. Everyrankavisitsacyclicintervalof49sites,whichintersects0..48since98>83. OntheintersectionthefixedpointforcesBprime[a]-B[a]=0mod83. Thusallorderedbanksagree;all351gapplacementsaredistinct. UniformtranslationofALLphysicalsitesandconjugationofALLtailchartsisabsorbedbysigma;normalizingB0removesthat83foldcoordinategauge. RecomputingquadraticchartsafteranunmatchedtranslationisNOTclaimedagauge. Sourcealphabetrotation/reversalisNOTabsorbedbyglyphnaming.',six_recipes_exactly_reproduced=True,eye_unopened_by_family=True))
 clock('stage2_definition_complete',members=351,reduced_permutations=checked);checkpoint('define351 distinct normalized public-clock bank geometries')
def pilot():
 clock('stage2_pilot_before');assert not (R/'PILOT1094.json').exists()
 frozen=R/'PILOT_FREEZE1094.json'
 sample=random.Random(1094300000).sample([p for p in ALL_PAIRS if p not in SIX],40);pairs=sorted(set(sample+SIX))
 write(frozen,dict(before_pilot=True,report_only=True,member_pairs=pairs,random_seed=1094300000,random_members=40,six_recipes=SIX,cases=[dict(recipe=n,case=0) for n in ['WIRELOOP','SCRIM']],nulls='Matching1093strictnulls',cap_seconds=120,class_cap=65536,stop='FAMILY_WALL if >=10% of wrong-member calls cap; or either true member not COMPLETE with planted text present. Furtherfreshgatealwaysrequired.',price='13*351*meanpilotendtoendseconds; plus4*maxtrueendtoendseconds safety allowance. Fit about100min atoneworker; otherwisefreezeappropriatesubfamilybeforenewplants.',definition=pin(R/'FAMILY_DEFINITION1094.json')))
 checkpoint('freeze report-only geometry price pilot before calls')
 rows=[];true_rows=[];wall=False
 # Read only exact already-revealed1093syntheticgatepaths.
 old=ROOT/'results/wiresel_1093_20261106'
 for name in ['WIRELOOP','SCRIM']:
  case=read(old/f'{name}_INPUT_SEAL1093.json')['cases'][0];ans=read(ROOT/case['answer']['path'])
  for kind in ['plant','null']:
   ct=read(ROOT/case[kind]['path'])['ciphertext']
   for pair in pairs:
    clock('pilot_member_before',case=name,kind=kind,pair=pair)
    m=member(pair);label=f'pilot_{name}_{kind}_{m["name"]}';tick=time.monotonic();obj,call=solve(m,ct,label);sel,_=ranked(obj,label);elapsed=time.monotonic()-tick
    true=(list(pair)==recipe(name)['gap4_indices'] and kind=='plant');found=any(w['text']==ans['plaintext'] for w in obj['witnesses']) if true else None
    row=dict(case=name,kind=kind,pair=pair,call=call,selection=sel,endtoend_seconds=elapsed,true_member=true,plant_found=found);rows.append(row)
    if true:true_rows.append(row)
    wrong=[r for r in rows if not r['true_member']];caps=sum(r['call']['status']!='COMPLETE' for r in wrong)
    write(G/'pilot_progress.json',dict(rows=rows,wrong_caps=caps))
    # Complete pilot sample unless the80minstagebudgetwouldbeviolated.
    if clock('pilot_member_complete')>4800:
     wall=True;break
   if wall:break
  if wall:break
 wrong=[r for r in rows if not r['true_member']];caps=sum(r['call']['status']!='COMPLETE' for r in wrong)
 alltrue=len(true_rows)==2 and all(r['call']['status']=='COMPLETE' and r['plant_found'] for r in true_rows)
 wall=wall or caps>=max(1,math.ceil(.1*len(wrong))) or not alltrue or len(rows)!=len(pairs)*4
 mean=sum(r['endtoend_seconds'] for r in rows)/len(rows);projection=13*351*mean+4*max((r['endtoend_seconds'] for r in true_rows),default=120)
 write(R/'PILOT1094.json',dict(report_only=True,rows=rows,member_sample=len(pairs),calls=len(rows),wrong_calls=len(wrong),wrong_caps=caps,true_members_found=alltrue,mean_seconds=mean,maximum_seconds=max(r['endtoend_seconds'] for r in rows),projected_full_pipeline_seconds=projection,projected_calls=13*351,status='FAMILY_WALL' if wall else 'PRICE_READY'))
 if wall:
  write(R/'FAMILY_STATUS1094.json',dict(status='FAMILY_WALL',reason='Wrongmembersroutinelycap,truemembernotrecovered,orstagebudget/sampleincomplete;seePILOT1094',family_gate='NOT_RUN',eye_sweep='NOT_AUTHORIZED'))
 else:freeze(projection,mean,true_rows)
 clock('stage2_complete',status='FAMILY_WALL' if wall else 'FROZEN',projected_seconds=projection,wrong_caps=caps);checkpoint('seal family price pilot and frozen member scope')
def freeze(projection,mean,true_rows):
 # About100minutes; also reserve enough of the210min total for mandatorycloseout.
 remaining=12600-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-900
 budget=min(6000,remaining);safe=max(13*mean,1e-6);count=351 if projection<=budget else max(4,min(350,int((budget-4*max(r['endtoend_seconds'] for r in true_rows))/safe)))
 pairs=ALL_PAIRS if count==351 else sorted(random.Random(1094400000).sample(ALL_PAIRS,count))
 excluded=[p for p in pairs if p not in SIX];assert len(excluded)>=4
 plants=random.Random(1094500000).sample(excluded,4)
 obj=dict(execution_pins=[pin(ROOT/'scripts'/p) for p in ['bs1094_common.py','bs1094_select.py','bs1094_campaign.py','bs1094_family.py','bs1094_sweep.py','m87_1091_models.py','m87_1091_census.py']],before_any_family_plant=True,definition=pin(R/'FAMILY_DEFINITION1094.json'),pilot=pin(R/'PILOT1094.json'),member_pairs=pairs,member_count=len(pairs),full_member_count=351,coverage_fraction=len(pairs)/351,choice='ALL' if count==351 else 'Uniformseed1094400000samplewithoutreplacement',draw_seed=1094500000,plant_pairs=plants,excluded_plant_pairs=SIX,gate_seed=1094200000,naming_seed_offset=3000,null_seed_offset=1000,cap_seconds=120,class_cap=65536,selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),table_sha256=TABLE_SHA,selection='RankunionofCOMPLETEclasses;deduplicatefullplaintexts,canonicalkeybytext,naming,membername;scorehighestthenlextext,naming,member. Neverrankpartialset. Memberhiddenfromselector.',gate='>=3/4freshcases>=1007/1027;everyresidualcertifiedbytwolegalkeysreencryptingall9bodies. Uniqueunionplaintextrequiresexact;unresolvedtrue-membercallfailscase. All4strictnullsrequiredCOMPLETEEMPTYineverymember. CapsUNRESOLVED.',sealing='Pushedfreezebeforeplants;inputsealspushedbeforesolving;outputselectionssealspushedbeforeseparategraderopensanswers. Proceduralseparationonly.',eye='Onlyifnewfamilygatepasses,pushFAMILY_EYE_FREEZE,then4strictEyeparentnullsallsamemembersbeforeexactlyoneEyesweep. Per-memberstatuses;COMPLETEclassesonly. Top5verbatimandA27v3reportonlyforeachnonemptymember.',workers=1,source_slot=1,full_pipeline_projected_seconds=projection,frozen_pipeline_projected_seconds=projection*len(pairs)/351)
 write(R/'FAMILY_FREEZE1094.json',obj)
 if count<351:
  (R/'FULL_FAMILY_PRICE1094.md').write_text(f'# Unsubmitted full-family job price\n\n351members;13packets;{13*351}calls;pilot estimate{projection:.3f}elapsedseconds at1worker. No submission made;lane3owns submission.\n\nFrozen local scope{len(pairs)}/351;uniform seed1094400000. Price includes census,serialization,selection,plusfourmaxtruecallallowances;notaworst-casebound. Per-callcap120s/65536classes. Full worst-case census cap{13*351*120}seconds plusserialization. SourceconstructionandGitdeliverynotbenchmarked;chargedtotasktime.\n')
if __name__=='__main__':globals()[sys.argv[1]]()
