"""Merge disjoint worker receipts; freeze widening only after complete base census."""
from cy1135_grammar import *
def records(paths):
 for path,family in paths:
  with Path(path).open() as fh:
   for line in fh:
    r=json.loads(line)
    if family is None or r['family']==family:yield r

def summarize(label,paths,expected):
 counts=collections.Counter();axes=collections.defaultdict(collections.Counter);fail=collections.Counter();surv=[];seen=set();ordered_keys=0
 for r in records(paths):
  assert r['id'] not in seen,r['id'];seen.add(r['id']);f=r['family'];status=r['status'];counts['grammar']+=1;axes[f]['grammar']+=1
  if status not in ['F_EXCLUDED','F_UNKNOWN']:counts['F']+=1;axes[f]['F']+=1
  if status in ['CORE_EXCLUDED','ADMITTED']:counts['1054']+=1;axes[f]['1054']+=1
  if status=='ADMITTED':
   counts['CORESCREEN2']+=1;axes[f]['CORESCREEN2']+=1;counts['MASKSAT']+=1;axes[f]['MASKSAT']+=1;surv.append({k:r[k] for k in ['id','family','mask','new_complete_rule','mechanical_keys']});ordered_keys+=len(r['core_keys'])
  kill=r.get('kill')
  if isinstance(kill,list):fail.update(kill)
  elif kill:fail[str(kill)]+=1
 assert seen=={r['id'] for r in expected},(len(seen),len(expected),len({r['id'] for r in expected}-seen))
 summary=dict(status='COMPLETE',label=label,grammar=len(expected),counts=dict(counts),axes={f:dict(c) for f,c in axes.items()},failure_facts=dict(fail),survivors=surv,ordered_surviving_namings=ordered_keys,new_complete_rules=sum(r['new_complete_rule'] for r in expected),new_fraction=sum(r['new_complete_rule'] for r in expected)/len(expected),details=[dict(file=pin(p),family_filter=f) for p,f in paths],Eye_reads=0,negative_scope='FandCOREdeaths are exact finite-domain contradictions.1054sourcefailures reject only these frozen two-source contracts, not the broader designs. Missing/UNKNOWNrules never count as excluded.')
 write(R/f'SCREEN_{label}_1135.json',summary);return summary

def initial_close():
 clock('stage2_partition_join_before');assert read(R/'SCREEN_PART_DECK_1135.json')['status']=='COMPLETE';base=read(G/'grammar_members.json');summary=summarize('INITIAL_COMPLETE',[(G/'initial3_screen.jsonl','FINITE'),(G/'part_deck_screen.jsonl',None)],base);summary['primary_duplicate_deck_rows_ignored']=sum(1 for r in records([(G/'initial3_screen.jsonl','DECK')]));write(R/'SCREEN_INITIAL_COMPLETE_1135.json',summary)
 assert read(R/'POWER1135.json')['status']=='POWERED';clock('stage2_complete',grammar=summary['grammar'],counts=summary['counts']);checkpoint('stage2 complete all32767designs merge disjoint workers and power');return summary

def widening_freeze():
 clock('stage3_before');base=read(R/'SCREEN_INITIAL_COMPLETE_1135.json');assert not base['survivors'],'Initial survivors require Eye branch, not zero-survivor widening'
 # All final survivor counts may tie at zero; first compare pre-core kills.
 # This inverts the least-rejecting structural/source axis rather than choose
 # a rule by unexamined Eye output. DECKwins an exact tie deterministically.
 selected=max(base['axes'],key=lambda f:(base['axes'][f].get('1054',0)/base['axes'][f]['grammar'],f=='DECK'))
 rows=[];initial={(r['family'],r['mask']) for r in read(G/'grammar_members.json')}
 for value in range(1<<14):
  mask=value<<13
  if (selected,mask) in initial:continue
  # mask0DECKwas removed as the cross-axis alias even if not in initialset.
  if mask==0:continue
  rows.append(dict(id=f'{selected}_W_{mask:07x}',family=selected,mask=mask,new_complete_rule=mask.bit_count()>=3,mechanical_keys=1))
 assert len(rows)==16382;write(G/'widening_members.json',rows)
 write(R/'WIDENING_FREEZE1135.json',dict(status='FROZEN_BEFORE_WIDENED_SCREENING',trigger='Complete initial grammar has zero MASKSATsurvivors',base=pin(R/'SCREEN_INITIAL_COMPLETE_1135.json'),selected_family=selected,axis_rule='Fewestpre-coreF/sourcekills(max1054retentionfraction);DECKwinsanexacttie',axes_before=base['axes'],change='Move14localconjugatinggeneratorsfrompositions0..13to13..26;allotherstate/read/chart/naming/source/thresholdrulesunchanged',count=len(rows),removed_overlap='mask0andonecommonposition13maskarealreadyrepresented;noothercross-grammarconjugacybythefrozenread-bank/centralizerproof',new_fraction=sum(r['new_complete_rule'] for r in rows)/len(rows),members=pin(G/'widening_members.json'),equivalence=pin(R/'GRAMMAR1135.md'),workers_at_most=2,threads_each=1,partition='First8191andlast8191members;readonlyqualifiednativeartifacts',consumer_and_source_unchanged=True,Eye_reads=0))
 for part in range(2):write(G/f'widen_part_{part}.json',rows[part*8191:(part+1)*8191])
 checkpoint('stage3 freeze16382new generator-location variants on least-killed axis');return rows

def widening_close():
 clock('stage3_widening_join_before');rows=read(G/'widening_members.json');summary=summarize('WIDENING_COMPLETE',[(G/'widen_0_screen.jsonl',None),(G/'widen_1_screen.jsonl',None)],rows);initial=read(R/'SCREEN_INITIAL_COMPLETE_1135.json');total=dict(grammar=initial['grammar']+summary['grammar'],new_complete_rules=initial['new_complete_rules']+summary['new_complete_rules'],survivors=initial['survivors']+summary['survivors']);total['new_fraction']=total['new_complete_rules']/total['grammar'];total['verdict']='GRAMMAR_EXCLUDED' if not total['survivors'] else 'SURVIVORS_REQUIRE_EYE_CENSUS';total.update(initial=pin(R/'SCREEN_INITIAL_COMPLETE_1135.json'),widening=pin(R/'SCREEN_WIDENING_COMPLETE_1135.json'),Eye_imports=0,scope='Admission-excluded is a union of source-contract rejections and exact finiteF/ordered-cell contradictions; no broad deck or plaintext-family exclusion.')
 write(R/'GRAMMAR_DISPOSITION1135.json',total);clock('stage3_widening_complete',grammar=total['grammar'],survivors=len(total['survivors']));checkpoint('stage3 complete widened grammar and route all survivors to Eye census');return total
if __name__=='__main__':
 if sys.argv[1]=='initial':initial_close()
 elif sys.argv[1]=='widen':widening_freeze()
 elif sys.argv[1]=='join':widening_close()
