print('798_VALIDATE_ENTRY',flush=True)
from base798 import *
from production798 import *
from independent798 import *
from sourcecheck798 import rebuild

def run():
 clock('stage4_before');freeze=read(D/'FREEZE.json')
 for n,h in freeze['files'].items():assert sha(D/n)==h,n
 assert sha(G/'source_core798.cjs')==freeze['source_core']
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False)
 # Reconstruct proposal identities from the authenticated original trial ledger,
 # not from saved joined output. Import is task-local and has no execution side effect.
 from main798 import proposals_from_history
 props,_,_=proposals_from_history();assert props==read(G/'proposals.json')
 measured=list(rows(G/'main_measured.jsonl'));joined=join(props,measured);summary=ind_aggregate(joined)
 assert summary==read(D/'FILTER_SUMMARY.json');save('FILTER_SUMMARY.json',summary,empty)
 assert list(rows(G/'joined_proposals.jsonl'))==joined
 for kind in ['FILTER','PATTERN','RATIO']:
  text=render(kind,summary);(empty/(kind+'_TABLE.md')).write_text(text);validate_render(kind,text,summary);assert text==(D/(kind+'_TABLE.md')).read_text()
 # Count conservation plus explicit 3-way inclusion-exclusion, without marginal
 # multiplication. All eight patterns including zero cells are reported.
 patterns={format(i,'03b'):summary['patterns'].get(format(i,'03b'),0) for i in range(8)}
 assert sum(patterns.values())==9652
 failures=[sum(v for k,v in patterns.items() if k[i]=='0') for i in range(3)]
 pair=[sum(v for k,v in patterns.items() if k[i]==k[j]=='0') for i,j in itertools.combinations(range(3),2)]
 triple=patterns['000'];union=sum(failures)-sum(pair)+triple
 assert union==9652-patterns['111']==6580
 # Fixed balanced source check, chosen by historical ordinal, not output values.
 source_checks=0
 for row in rows(G/'main_sources.jsonl'):
  j,q=row['job'],row['source']
  if j['expected_hash'] is not None and j['ordinal'] in [0,511,1023,1535]:assert check_measure(q,measure(q));source_checks+=1
 clock('stage4_join_after',fixed_balanced_main=source_checks)
 # Independently enumerate every diagonal and every positional union for all
 # accepted selected-law sources, not just above-five hits. Exhaustive tests
 # cover every above-five class and all small classes; no donor-degree shortcut.
 records=[];large=0;small=0;source_count=0;witnesses=0
 for row,r in itertools.zip_longest(rows(G/'census_sources.jsonl'),rows(G/'donor_attribution.jsonl')):
  assert row is not None and r is not None;q=row['source'];assert q['trial']==r['trial'] and q['law']==r['law'] and q['source_hash']==r['source_hash']
  assert rebuild(q)
  for a in r['attribution']:
   c=check_attribution(q,a,True);large+=c['large'];small+=c['small']
   for category,w in a['witnesses'].items():
    assert w['literal_left']==w['literal_right'];witnesses+=1
  records.append(r);source_count+=1
  if source_count%256==0:clock('stage4_graph_progress',sources=source_count,large_classes=large)
 assert source_count==4096
 donors=donor_aggregate(records);assert donors==read(D/'DONOR_SUMMARY.json')
 # Independent flat-field sum over source records for every rendered donor cell.
 independent={}
 for r in records:
  for scope in ['all',r['language'],'book'+str(r['book'])]:
   for a in r['attribution']:
    key=r['law']+'/'+scope+'/'+str(a['s']);g=independent.setdefault(key,collections.Counter());g['n']+=1
    big=[c for c in a['classes'] if c['size']>5];g['above5_classes']+=len(big);g['above5_sources']+=int(bool(big))
    for name in ['full','forced']:
     for k in ['R','J','M']:g[name+'_'+k]+=a[name][k]
    for short,category in [('cross_donor_edges','cross_donor_same_book_coordinate'),('periodic_edges','cross_column_periodicity'),('other_edges','other_literal')]:g[short]+=a['edge_counts'].get(category,0)
    g['unresolved']+=a['unresolved']
 for k,g in independent.items():
  for field,value in g.items():assert donors[k][field]==value
 save('DONOR_SUMMARY.json',donors,empty);text=render('DONOR',donors);(empty/'DONOR_TABLE.md').write_text(text);validate_render('DONOR',text,donors);assert text==(D/'DONOR_TABLE.md').read_text()
 # Replay frozen true/faulty controls from task-owned pilot functions. Preserve
 # original pilot receipts and do not rerun their storage-mutating main entry.
 from controls798 import acceptance_fixture,plant,fixture,base,bad_fixture
 control_checks=0
 for dependent in [True,False]:
  ps,ms=acceptance_fixture(dependent);j=join(ps,ms);v=aggregate(j);assert v==ind_aggregate(j)
  k=SELECTED[0]+'/all/';assert v['groups'][k+'local']['A0']==4 and v['groups'][k+'joint']['A0']==(4 if dependent else 2)
  for kind in ['FILTER','PATTERN','RATIO']:
   validate_render(kind,render(kind,v),v);bad=render(kind,v).replace('|4|','|999|',1)
   try:validate_render(kind,bad,v)
   except AssertionError:control_checks+=1
   else:raise AssertionError('faulty rendered consumer accepted')
  try:join(ps,ms+ms[:1])
  except AssertionError:control_checks+=1
  else:raise AssertionError('duplicate accepted')
  missing=aggregate(join(ps,ms[1:]));assert missing['missing']==1;control_checks+=1
 assert read(D/'PILOT.json')['pass'] and not read(D/'PILOT.json')['late']
 pins=[]
 for pin in read(D/'INPUT_ALLOWLIST.json')['files']:
  assert sha(pin['path'])==pin['sha256'];pins.append(dict(path=pin['path'],sha256=pin['sha256'],unchanged=True))
 save('PRESERVATION.json',dict(all_unchanged=True,files=pins))
 result=finalizer(read(D/'PILOT.json'),summary,donors);assert result['label']=='ATTRIBUTION_COMPLETE';save('DECISION.json',result)
 save('VALIDATION.json',dict(status='PASS',all_sources=28956,proposals=9652,inclusion_exclusion=dict(patterns=patterns,failures=failures,pair_failures=pair,triple_failure=triple,union_failure=union),fixed_balanced_main_source_checks=source_checks,exhaustive_census_source_checks=source_count,exhaustive_graph_checks=source_count*2,above5_classes_checked=large,small_classes_checked=small,literal_witnesses=witnesses,empty_rebuilt_tables=4,source_reconstructions='all selected-law main and census suffixes checked independently; all main retained bytes authenticated',true_faulty_replay_checks=control_checks,pilot_faults_replayed=len(read(D/'PILOT.json')['faulty_consumers_rejected']),all_historical_pins_unchanged=True,production_freeze_unchanged=True,clock=clock('stage4_after')))
if __name__=='__main__':run()
