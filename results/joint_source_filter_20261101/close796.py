print('796_CLOSE_ENTRY',flush=True)
from base796 import *
from production796 import *
from independent796 import *
from pilot796 import acceptance_fixture,plant,fixture,base,insert,bad_fixture
from sourcecheck796 import rebuild

def run():
 clock('validation_after_failed_pilot_before',delivery=True)
 assert not (D/'FREEZE.json').exists() and not (G/'main_sources.jsonl').exists() and not (G/'census_sources.jsonl').exists()
 assert read(G/'pilot_complete_ordered_0.watch.json')['status']!=0
 empty=G/'failed_control_empty_validation';empty.mkdir(exist_ok=False)
 sources=list(rows(G/'pilot_sources.jsonl'));source_checks=0;suffix_checks=0
 for row in sources:
  q=row['source'];assert check_measure(q,measure(q));source_checks+=1
  if q['law'] in SELECTED:assert rebuild(q);suffix_checks+=1
 q=plant();attrs=[attribute(q,s) for s in [0,3]]
 for a in attrs:check_attribution(q,a)
 donors=donor_aggregate([dict(law=q['law'],language=q['language'],book=q['book'],attribution=attrs)])
 controls={};faults=[];table_count=0
 for name,dep in [('dependent',True),('independent',False)]:
  ps,ms=acceptance_fixture(dep);j=join(ps,ms);summary=ind_aggregate(j);assert summary==aggregate(j)
  original=G/('pilot_'+name);assert read(original/'summary.json')==summary
  prefix=SELECTED[0]+'/all/';local=summary['groups'][prefix+'local'];ret=summary['groups'][prefix+'joint'];disc=summary['groups'][prefix+'companion_discard']
  assert [local['n'],local['A0'],local['A3']]==[8,4,4]
  assert [ret['n'],ret['A0'],ret['A3']]==([4,4,4] if dep else [4,2,2])
  assert [disc['n'],disc['A0'],disc['A3']]==([4,0,0] if dep else [4,2,2])
  controls[name]=dict(local=local,joint=ret,companion_discard=disc,ratios=summary['ratios'][SELECTED[0]+'/all'])
  for kind in SCHEMAS:
   v=donors if kind=='DONOR' else summary;text=render(kind,v);assert text==(original/(kind+'.md')).read_text();validate_render(kind,text,v)
   (empty/(name+'_'+kind+'.md')).write_text(text);table_count+=1
   for column in range(len(SCHEMAS[kind])):
    lines=text.splitlines();r=lines[2].strip('|').split('|');r[column]=str(int(r[column])+1) if r[column].lstrip('-').isdigit() else r[column]+'_wrong';lines[2]='|'+'|'.join(r)+'|'
    try:validate_render(kind,'\n'.join(lines)+'\n',v)
    except AssertionError:faults.append(name+'/'+kind+'/'+str(column))
    else:raise AssertionError('bad table accepted')
  assert -math.log2(sum(not p['bad_laws'] for p in ps)/len(ps))!=0;faults.append(name+'/attempts1_zero_cost')
  if dep:
   assert sum(not p['bad_laws'] for p in ps)/len(ps)!=.25;faults.append('dependent/marginal_product')
  try:assert aggregate([p for p in j if not p['bad_laws']])==summary
  except AssertionError:faults.append(name+'/drop_companion_rejects')
  else:raise AssertionError('dropped rejects accepted')
  missing=ms[1:];mj=join(ps,missing);mv=aggregate(mj);assert mv==ind_aggregate(mj) and mv['missing']==1
  fake=json.loads(canon(mv));fake['missing']=0
  try:assert fake==ind_aggregate(mj)
  except AssertionError:faults.append(name+'/missing_as_zero')
  else:raise AssertionError('missing accepted as zero')
  try:join(ps,ms+ms[:1])
  except AssertionError:faults.append(name+'/duplicate_identity')
  else:raise AssertionError('duplicate accepted')
 # Recount every other saved rehearsal stream through its actual proposal join.
 ps=read(G/'pilot_proposals.json')
 for name,props in [('historical',ps),('dependent_missing',acceptance_fixture(True)[0]),('independent_missing',acceptance_fixture(False)[0])]:
  folder=G/('pilot_'+name);ms=list(rows(folder/'serialized.jsonl'));j=join(props,ms);s=ind_aggregate(j);assert s==read(folder/'summary.json')
  for kind in SCHEMAS:
   v=donors if kind=='DONOR' else s;text=render(kind,v);validate_render(kind,text,v);assert text==(folder/(kind+'.md')).read_text();(empty/(name+'_'+kind+'.md')).write_text(text);table_count+=1
 # The illegal fixture is source-backed in all three cells.
 ps,ms=acceptance_fixture(True);ps[0]=dict(ps[0],bad_laws=sorted(LAWS),retained=False)
 for i,l in enumerate(LAWS):
  q=fixture(l,bad_fixture()['pt'],trial=ps[0]['trial']);m=measure(q);m.update(slot=0,ordinal=0,attempt=0);ms[i]=m
 j=join(ps,ms);s=ind_aggregate(j);assert s==read(G/'pilot_illegal/summary.json')
 for kind in SCHEMAS:
  v=donors if kind=='DONOR' else s;text=render(kind,v);validate_render(kind,text,v);assert text==(G/'pilot_illegal'/(kind+'.md')).read_text();(empty/('illegal_'+kind+'.md')).write_text(text);table_count+=1
 boundaries=[];geometry=[]
 for n in [23,24,26,27]:
  pt=base();plan=insert(pt,[0,1],[30,35],list(range(700000,700000+n)),0);q=fixture(SELECTED[0],pt,plan,[dict(at=700000,end=700000+n)])
  for s in [0,3]:
   a=attribute(q,s);check_attribution(q,a);assert a['forced']['J']==(n-s if n>=24+s else 0);boundaries.append(dict(n=n,s=s,J=a['forced']['J']))
 assert boundaries[-3]['J']==0 and boundaries[-1]['J']==24;faults.append('s3_26_27_eligibility')
 pt=base();plan=insert(pt,[0,1,2],[30,33,36],list(range(800000,800032)),0)+insert(pt,[3,4,5],[20,23,26],list(range(800000,800032)),1)
 q=fixture(SELECTED[0],pt,plan,[dict(at=10,end=42),dict(at=10,end=42)]);a=attribute(q,0);check_attribution(q,a);assert a['full']['largest']==6 and a['forced']['largest']==3
 faulty=json.loads(canon(a));faulty['full']['largest']=3
 try:check_attribution(q,faulty)
 except AssertionError:faults.append('donor_count_as_literal_class')
 else:raise AssertionError('donor degree shortcut accepted')
 save('LITERAL_JOIN_CONTROL.json',dict(trial=q['trial'],forced_largest=3,literal_largest=6,full=a['full'],forced=a['forced'],witnesses=a['witnesses'],above5_classes=sum(c['size']>5 for c in a['classes']),scope='Synthetic supplied control only; no accepted-census attribution'))
 for kind in ['periodic','other','clipped_overwrite','zero_offset']:
  pt=base();plan=[];traces=[]
  if kind=='periodic':plan=insert(pt,[0,1],[30,35],[7,8,9]*12,0);traces=[dict(at=0,end=36)]
  elif kind=='other':insert(pt,range(6),[30+3*i for i in range(6)],list(range(850000,850032)))
  elif kind=='clipped_overwrite':
   plan=insert(pt,[0,1,2],[70,75,80],list(range(860000,860040)),0);traces=[dict(at=0,end=40)];plan+=insert(pt,[1],[90],list(range(870000,870010)))
  else:plan=insert(pt,[0,1],[30,30],list(range(880000,880032)),0);traces=[dict(at=0,end=32)]
  q=fixture(SELECTED[0],pt,plan,traces)
  for s in [0,3]:a=attribute(q,s);check_attribution(q,a);geometry.append(dict(kind=kind,s=s,edges=a['edge_counts'],loss=a['loss']))
 assert len(faults)==79
 states=read(D/'RESIDUAL_STATES.json');assert states['states_enumerated']==2 and states['rejections']==0 and [r['effect'] for r in states['states']]==[True,False]
 # Recreate exactly the historical two-state involution and verify every held
 # quantity and the stored observations independently; no new random draws.
 pt=base();plan=insert(pt,[0,1],[28,29],list(range(950000,950024)),0)
 insert(pt,range(2,8),[40+4*i for i in range(6)],list(range(960000,960028)));insert(pt,[0,1],[67,67],list(range(970000,970024)))
 null=[p[:] for p in pt]
 for i,a,b in states['swaps']:null[i][a],null[i][b]=null[i][b],null[i][a]
 assert opening(pt)==opening(null)==PREFIX and all(collections.Counter(x)==collections.Counter(y) for x,y in zip(pt,null))
 for o in plan:assert pt[o['body']][o['start']:o['end']]==null[o['body']][o['start']:o['end']]
 for p,r in zip([pt,null],states['states']):
  assert digest(p)==r['hash'];q=fixture(SELECTED[0],p,plan,[dict(at=0,end=24)]);m=measure(q);check_measure(q,m)
  assert m['s0']==r['s0'] and m['s3']==r['s3']
 flags=dict(failed=True,late=False,incomplete=True);assert label(flags)=='FAILED_CONTROL'
 result=dict(label='FAILED_CONTROL',flags=flags,reason='Required pre-census budget-fit pilot assertion failed. Task says Failure stops. No source census or real-census attribution was begun.',forecast_seconds=9680.760774582872,available_before_reserve_seconds=8814.387262,proposals_measured=0,proposal_target=9652,census_sources_attributed=0,census_source_target=4096,pilot_distinct_source_fixtures=len(sources),source_controls_pass=True,budget_control_pass=False,control_order='NO_CENSUS_STARTED',historical_781='FAILED_CONTROL unchanged',historical_793='CONTROL_ORDER_MISSED unchanged',family_credit=0,key_bits=0,gate_credit=0,readable_eye_text_sought=False)
 save('DECISION.json',result)
 save('CONTROL_VALIDATION.json',dict(status='PASS_WITHIN_FIXTURE_SCOPE_ONLY',actual_source_fixtures=source_checks,independent_suffix_checks=suffix_checks,rendered_tables_rebuilt=table_count,faulty_consumers_rejected=len(faults),faults=faults,acceptance_controls=controls,eligibility=boundaries,geometry=geometry,exhaustive_residual_states=2,budget_control='FAILED_UNCHANGED',census_credit=False,clock=clock('validation_after_failed_pilot_after',delivery=True)))
 preservation=[]
 for pin in read(D/'INPUT_ALLOWLIST.json')['files']:
  assert sha(pin['path'])==pin['sha256'];preservation.append(dict(path=pin['path'],sha256=pin['sha256'],unchanged=True))
 save('PRESERVATION.json',dict(all_unchanged=True,files=preservation))
 save('REPAIRS.json',dict(before_census=True,production_census_started=False,setup_repairs=[dict(fault='Pilot fixed-identity concatenation duplicated a slot1 source already retained in the first two attempts.',consumer_response='Production join rejected the duplicate identity.',repair='Take the fixed identity union without replacing a historical trial.',failed_child_collected=True),dict(fault='Ratio renderer iterated noncanonical dictionary order, so JSON round-trip changed row order.',consumer_response='Actual rendered-table validator rejected the ordering mismatch.',repair='Sort the two nested ratio keys before rendering.',failed_child_collected=True)],terminal_failure=dict(kind='pilot budget-fit assertion',forecast_seconds=9680.760774582872,available_seconds=8814.387262,action='STOP; no corrected budget model, retry, main source reconstruction, or accepted-census attribution',qualification='The failed model linearly charges cold book/import setup per source and uses len(ms) after fixture reuse (24 rather than the 15 historical fixtures) for its Node term. The numeric forecast is not a measured full-chain runtime. It is not changed after failure.'),value_changing_main_repairs=0,late_controls_restore_no_credit=True))
 save('EXECUTABLE_MANIFEST.json',dict(files={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cjs','.cpp']},unchanged_bootstrap=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(x in p.relative_to(G).parts for x in ['tmp','cache']) or p.name=='watch796':continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),scope='Task-owned generated data and collected failed-launch logs; no executable/cache/tmp committed.'))
 print(canon(result),flush=True)
if __name__=='__main__':run()
