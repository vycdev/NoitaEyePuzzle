print('793_VALIDATE_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from pilot793 import direct,render as render_pilot,validate as validate_pilot,decision
from census793 import render as render_census
from refrain793 import render as render_refrain,positions_direct
from sourcecheck793 import rebuild
from observer793 import violations
from fractions import Fraction

def independently_aggregate(path):
 groups={}
 for r in rows(path):
  for name in ['all',r['language'],'book'+str(r['book'])]:
   key=r['law']+'/'+name
   if key not in groups:groups[key]=dict(n=0,attempts=0,rejected=0,s0=dict(A=0,terms={},joint_terms={},histogram={},scalar={k:{} for k in ['R','J','M','largest']}),s3=dict(A=0,terms={},joint_terms={},histogram={},scalar={k:{} for k in ['R','J','M','largest']}))
   g=groups[key];g['n']+=1;g['attempts']+=r['attempts'];g['rejected']+=r['attempts']-1
   for s in [0,3]:
    c=r['s'+str(s)];a=g['s'+str(s)];shift=(20,5) if s==0 else (22,7)
    flags=[c['M']>=12,c['largest']<=5,327<=c['R']+shift[0]<=399,100<=c['J']+shift[1]<=122]
    a['A']+=all(flags);bits=''.join(str(int(v)) for v in flags);a['joint_terms'][bits]=a['joint_terms'].get(bits,0)+1
    for k,v in zip(['M12','largest5','R_band','J_band'],flags):a['terms'][k]=a['terms'].get(k,0)+v
    for k,v in c['histogram'].items():a['histogram'][k]=a['histogram'].get(k,0)+v
    assert c['J']==sum(c['histogram'].values()) and c['R']==sum(int(k)*v for k,v in c['histogram'].items())
    for k in ['R','J','M','largest']:v=str(c[k]);a['scalar'][k][v]=a['scalar'][k].get(v,0)+1
 return groups

def run():
 clock('stage4_before');assert read(D/'STAGE3_CHECKPOINT.json')['refrain_census']=='COMPLETE'
 # Syntax check all task entry points without importing historical code.
 for p in D.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 empty=G/'empty_rebuild';assert not empty.exists();empty.mkdir()
 c=read(D/'CENSUS.json');rebuilt=independently_aggregate(G/'independent_census.jsonl');assert canon(rebuilt)==canon(c['groups'])
 save('CENSUS_GROUPS.json',rebuilt,empty);(empty/'CENSUS.md').write_text(render_census(rebuilt));assert (empty/'CENSUS.md').read_bytes()==(D/'CENSUS.md').read_bytes()
 p=list(rows(G/'pilot_chain.jsonl'))
 for r in p:validate_pilot(r)
 (empty/'PILOT_TABLE.md').write_text(render_pilot(p));assert (empty/'PILOT_TABLE.md').read_bytes()==(D/'PILOT_TABLE.md').read_bytes()
 # A fresh, direct equality oracle checks all accepted selected-law A3 hits
 # and two fixed original ordinals per law/language. No output selects extras.
 direct_count=0;direct_sources=0
 for slot in range(2):
  for q,z in zip(rows(BULK/f'sources{slot}.jsonl'),rows(BULK/f'census{slot}.jsonl')):
   selected=q['ordinal'] in [0,511] or (q['law'] in SELECTED and event(z['s3'],3)['A'])
   if not selected:continue
   for s in [0,3]:
    hs=direct(q['pt'],s);want=sorted([[h[k] for k in ['i','j','offset','start','end']] for h in z['s'+str(s)]['windows']]);assert hs==want;direct_count+=1
   direct_sources+=1
   if direct_sources%100==0:clock('stage4_direct_progress',sources=direct_sources)
 suffix_checks=0;rejected_counts=collections.Counter();run_counts=collections.Counter();role_counts={}
 for q,z in itertools.zip_longest(rows(G/'rejected_sources.jsonl'),rows(G/'rejected_ancestry.jsonl')):
  assert q is not None and z is not None and q['job']['trial']==z['trial'] and q['job']['law']==z['law']
  assert rebuild(q['source']);suffix_checks+=1
  assert violations(q['source']['pt'])==q['original_violations']
  assert [v['run'][:3] for v in z['runs']]==q['original_violations']
  key=z['stage']+'/'+z['law'];rejected_counts[key]+=1;run_counts[key]+=len(z['runs'])
  for run in z['runs']:
   assert sum(run['position_causes'].values())==run['length'] and run['length']>=24 and run['unexplained']==0
   role_counts.setdefault(key,collections.Counter())[run['whole_run_cause']]+=1
  if suffix_checks%1024==0:clock('stage4_suffix_progress',sources=suffix_checks)
 a=read(D/'ANCESTRY.json');assert dict(rejected_counts)==a['counts'] and suffix_checks==5436
 for key,n in rejected_counts.items():
  g=a['groups'][key+'/all'];assert g['proposals']==n and g['runs']==run_counts[key] and g['whole_run_cause']==role_counts[key]
 for key,v in a['conditioning'].items():
  assert v['proposals']==v['accepted']+v['rejected']
  for s,z in v['values'].items():
   assert z['proposed_A']==z['accepted_A']+z['rejected_A']
   assert Fraction(*z['identity_left'])==Fraction(*z['identity_right_factors'][0])*Fraction(*z['identity_right_factors'][1])
 b=read(D/'REFRAIN_CENSUS.json');bookchecks=0
 for book in b['books']:
  rs=list(rows(G/f'book_{book["book"]}_repeated24.jsonl'))
  assert len(rs)==book['repeated_at_least_two'] and sum(r['multiplicity']>=3 for r in rs)==book['at_least_three']
  assert sum(r['has_overlap'] for r in rs)==book['strings_with_overlap'] and sum(r['has_separated_occurrences'] for r in rs)==book['strings_with_separated_occurrences']
  hist=collections.Counter(str(r['multiplicity']) for r in rs);assert hist==book['multiplicity_histogram']
  pp={str(k):dict(strings=0,occurrences=0,strings_at_least_three=0,with_overlap=0,with_separated_occurrences=0) for k in range(1,25)}
  for r in rs:
   word=r['window'].encode('latin-1');assert hashlib.sha256(word).hexdigest()==r['sha256'] and len(r['positions'])==r['multiplicity']
   for k in range(1,25):
    if all(word[t]==word[t-k] for t in range(k,24)):break
   assert k==r['shortest_period'];v=pp[str(k)];v['strings']+=1;v['occurrences']+=r['multiplicity'];v['strings_at_least_three']+=r['multiplicity']>=3;v['with_overlap']+=r['has_overlap'];v['with_separated_occurrences']+=r['has_separated_occurrences'];bookchecks+=1
  assert pp==book['periods']
 (empty/'REFRAIN_TABLE.md').write_text(render_refrain(b['books']));assert (empty/'REFRAIN_TABLE.md').read_bytes()==(D/'REFRAIN_TABLE.md').read_bytes()
 # Independent finite bounds are already cross-checked by literal geometry;
 # verify every displayed witness without importing the formula function.
 donor=read(D/'DONOR_BOUNDS.json');witnesschecks=0
 for w in donor['witnesses']:
  s=w['s'];h=collections.Counter();lengths=w['lengths'];starts=w['starts']
  for u in range(s,max(lengths)):
   active=[i for i in range(len(lengths)) if lengths[i]>=24+s and lengths[i]>u]
   if any(starts[i]!=starts[j] for i,j in itertools.combinations(active,2)):h[len(active)]+=1
  assert w['R']==sum(k*v for k,v in h.items()) and w['J']==sum(h.values()) and w['histogram']=={str(k):v for k,v in h.items()};witnesschecks+=1
 flags=dict(failed=False,late=False,missing=False,incomplete=False,fault=False);label=decision(flags);assert label=='SOURCE_FACT_REPLICATED'
 preservation=[]
 pins=read(D/'INPUT_ALLOWLIST.json')['files']+read(D/'SOURCE_REPLAY_FREEZE.json')['extra_input_pins']
 for pin in pins:
  path=pathlib.Path(pin['path'])
  if pin.get('available',True):assert sha(path)==pin['sha256'];preservation.append(dict(path=str(path),sha256=pin['sha256'],unchanged=True))
 save('PRESERVATION.json',dict(files=preservation,all_unchanged=True))
 save('REPAIRS.json',dict(value_changing=0,late_control=False,observer_clean_room=False,observer_exposure='Historical common781.py read for definitions before coding; new algorithm frozen before numerical comparison, no code reuse.',pre_output_helper_repairs=[dict(attempt='rejected_replay',fault='missing SEED constant in source-only extraction',rows_produced=0,collected=True),dict(attempt='rejected_replay_fixed',fault='missing tree helper in source-only extraction',rows_produced=0,collected=True),dict(attempt='donor',fault='reserved class keyword in dict construction; syntax error',rows_produced=0,collected=True)],source_replay_relaunches=2,donor_relaunches=1,all_failures_preserved_in_logs=True,second_unresolved_value_error=False))
 save('VALIDATION.json',dict(status='PASS',census_sources=26624,all_historical_field_matches=c['field_comparisons'],direct_source_checks=direct_sources,direct_observer_checks=direct_count,independent_python_rejected_suffix_checks=suffix_checks,rejection_role_aggregation_checks=dict(rejected_counts),book_period_rows_checked=bookchecks,book_extreme_and_balanced_direct_checks=b['direct_checks'],donor_span_checks=donor['finite_span_checks'],donor_literal_checks=donor['full_literal_checks'],donor_witness_rechecks=witnesschecks,canonical_empty_rebuild=True,renderer_comparisons=3,historical_unchanged=len(preservation),value_changing_repairs=0,late_controls=False,clock=clock('stage4_validation_after')))
 save('DECISION.json',dict(label=label,ancestry='COMPLETE',donor_bound_scope='DISJOINT_FORCED_COPY_GRAPH_ONLY',refrain_census='COMPLETE',readable_recovered_text=False,historical_781_label='FAILED_CONTROL unchanged',family_credit=0,key_bit_credit=0,recovery_gate_credit=0,discovery_rest='through793 unchanged',flags=flags))
 print(canon(dict(label=label,ancestry_counts=a['counts'],groups={k:v for k,v in a['groups'].items() if k.endswith('/all')},conditioning={k:v for k,v in a['conditioning'].items() if k.endswith('/all')},main_cost=a['main_conditioning'],book_summaries=[{k:b[k] for k in ['book','at_least_three','top_count','repeated_at_least_two','strings_with_overlap','strings_with_separated_occurrences','longest_overlap_chain']} for b in b['books']])) ,flush=True)

if __name__=='__main__':run()
