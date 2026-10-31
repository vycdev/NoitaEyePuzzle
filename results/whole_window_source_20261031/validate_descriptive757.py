import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
from stage2757 import wholecheck

def literal_independent(S):
 H=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j]
  for offset in range(1-len(a),len(b)):
   left=max(OPEN[i]+1,OPEN[j]+1-offset,0,-offset);right=min(len(a),len(b)-offset);runs=[];current=[]
   for t in range(left,right):
    if a[t]==b[t+offset]:current.append(t)
    else:
     if len(current)>=24:runs.append(current)
     current=[]
   if len(current)>=24:runs.append(current)
   H.extend(dict(i=i,j=j,start=r[0],other_start=r[0]+offset,length=len(r)) for r in runs)
 return H

def main():
 clock('descriptive_rebuild_before',delivery=True);source=load(P/'SOURCE_AUDIT.json');by={(r['trial'],r['law']):r for r in source['rows']};ids=set(balanced(757012000,8));checked=slow=0
 for s in stream(G/'source_audit.jsonl'):
  if s.get('status'):continue
  wholecheck(s);r=by[s['trial'],s['law']];assert objsha(s)==r['hash'];c=components_bfs(s['plaintext_H']);m=mapstats(c,s['plaintext_H']);assert (m['R'],m['J'],m['M'],m['rigid_run_count'],m['longest_run'])==(r['R'],r['J'],r['M'],r['rigid_runs'],r['longest']);assert rigid_independent(c)==(r['rigid_runs'],r['longest']);z=Counters.lag_count(s['pt']);assert z['lag_counts']==s['curves']['same'] and z['opportunities']==s['curves']['opp'];checked+=1
  if s['trial'] in ids:
   assert literal_independent(s['pt'])==s['plaintext_H'];slow+=1
 # Rebuild every source table from the serialized audit rows without copying its aggregates.
 for a,d in source['table'].items():
  v=[r for r in source['rows'] if r['law']==a];assert len(v)==d['n']
  for f in ('R','J','M','rigid_runs','longest','max_class'):assert C.qs([r[f] for r in v])==d[f]
  shape=bool(v and .85*363<=d['R']['median']<=1.15*363 and .85*111<=d['J']['median']<=1.15*111 and all(r['max_class']<=7 for r in v));assert shape==d['shape']
 frag=load(P/'FRAGMENTATION.json')
 for a,d in frag['settings'].items():
  v=[r for r in frag['rows'] if r['law']==a];ct=collections.Counter()
  for r in v:ct.update(r['fragmentation'])
  assert dict(ct)==d['counts'];assert C.qs([r['rigid_run_count'] for r in v])==d['rigid_runs'];assert C.qs([r['longest_run'] for r in v])==d['longest']
 # Explicitly account for RECORD's planned slots wholly beyond the final body endpoint.
 record=frag['settings']['RECORD_RETURN_4'];all_slots=record['n']*9*8;inside=record['counts']['total'];discarded=all_slots-inside;full=dict(record['counts']);full['total']=all_slots;full['below_min']+=discarded
 save('FRAGMENTATION_ENDPOINT_ACCOUNTING.json',dict(status='LATE_DESCRIPTIVE',definition='Primary table counts planned quote occurrences whose start lies inside the final body. The old RECORD stream also proposed8 slots perbody before trimming; wholly beyond-end slots are discarded, with surviving length0.',record_started_inside_body=inside,record_wholly_beyond_endpoint=discarded,record_all_planned_slot_counts=full,fragmentation_label_unchanged=True))
 # Saved751 strata are independently recounted from the original rows.
 assoc=load(P/'J_SOURCE_ASSOCIATION.json');rows=[r for r in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/rows.jsonl') if r['id'] in ('K0','R_6_3')]
 for arm in ('K0','R_6_3'):
  av=[r for r in rows if r['id']==arm]
  for scope,fn in [('language',lambda r:r['language']),('book',lambda r:str(r['book']['id'])),('opening_root',lambda r:str(r['book']['id'])+':'+str(r['book']['start']))]:
   groups=collections.defaultdict(list)
   for r in av:groups[fn(r)].append(r)
   for k,v in groups.items():
    z=dict(n=len(v),S2_band=sum(45<=r['S2']<=95 for r in v),E8_window=sum(45<=r['S2']<=95 and r['E8'] is not None and 197*r['S2']<=1000*sum(r['lag_counts'][:8])<=257*r['S2'] for r in v),J_join=sum(45<=r['S2']<=95 and r['E8'] is not None and 197*r['S2']<=1000*sum(r['lag_counts'][:8])<=257*r['S2'] and r['J']>=90 for r in v));assert z==assoc['strata'][arm+'/'+scope][k],(arm,scope,k,z,assoc['strata'][arm+'/'+scope][k])
 save('DESCRIPTIVE_REBUILD.json',dict(status='PASS',source_objects_recounted=checked,independent_literal_source_detectors=slow,source_and_fragment_aggregate_tables_exact=True,all_saved751_strata_recounted_with_exact_integer_E8_window=True,canonical_comparison=True,not_used_by_any_gate=True));clock('descriptive_rebuild_checkpoint',delivery=True)
if __name__=='__main__':main()
