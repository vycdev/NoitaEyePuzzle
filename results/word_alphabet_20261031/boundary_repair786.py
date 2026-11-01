print('786_BOUNDARY_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V

def run():
 clock('repair1_boundary_before');source=list(rows(G/'fixtures'/'WORD_CANDIDATE'/'rows.jsonl'));target=copy.deepcopy(source[0]);target.update(S2=45,E8=15/45,bins=[4,11,10,20,17],raw_bins=[4,11,10,20,17],event_bins=[4,11,10,20,17],rank_bins=[4,11,10,20,17]);lag=[0]*64
 for i,v in zip([0,4,8,16,32],target['bins']):lag[i]=v
 target['lag']=lag;target['lag_counts']=lag;V.augment(target);source[0]=target;expected=dict(collections.Counter(r['id'] for r in source));V.guard(source,'fixture',expected);assert target['gates']['S2_band'] is True
 # Execute the requested wrong code at the exact exposed boundary.
 wrong=copy.deepcopy(source);wrong[0]['gates']['S2_band']=45<wrong[0]['S2']<=95
 try:V.guard(wrong,'fixture',expected);raise RuntimeError('exclusive45 escaped')
 except AssertionError:pass
 # Integrated row→join→comparison→shape→sealed finalizer and renderer, not an
 # isolated predicate. Every serialized fixture is rerun before the fresh cohort.
 cases=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['cases']:
  folder=G/'fixtures'/f['label'];rs=list(rows(folder/'rows.jsonl'));z=V.tables(rs,'fixture',dict(collections.Counter(r['id'] for r in rs)));p=read(folder/'primitive.json') if f['label']=='WORD_MIXED' else V.primitive(z);assert digest(z)==f['table_hash'];assert V.finalize(p,folder)==f['actual'];assert V.renderer(z,f['actual'])==(folder/'render.md').read_text();cases.append(f['label'])
 save('BOUNDARY_REPAIR1.json',dict(passed=True,exact_S2=45,inclusive_production=True,exclusive_wrong_code_rejected=True,serialized_fixture_hash=digest(source),integrated_labels_replayed=cases,retirement='Every initial source-census and study-pilot draw is retired, with no main credit. Fresh source/pilot/main seeds are sealed before new draws.',scientific_function_values_changed=False,repair_class='LOGIC_REPAIR1: missing required boundary execution, repaired with full fresh redraw rather than retroactive control credit.',clock=clock('repair1_boundary_after')))
 r=read(D/'REPAIRS.json');r.append(dict(type='LOGIC_REPAIR1',reason='Required exclusive45 boundary mutation was not executed at45 before the first study arm.',fix='Execute exact-boundary consumer and integrated all-label rehearsal; retire initial source cohort and partial pilot; redraw all study sources/pilot/main under fresh sealed seeds.',scientific_function_values_changed=False,fresh_redraw=True,receipt='BOUNDARY_REPAIR1.json'));save('REPAIRS.json',r)
 s=state();s['repairs']['logic']=1;s.update(controls_done=True,failed_control=False,complete=False);seal(s);save('RETIRED_COHORT1.json',dict(reason=r[-1],raw_source_census='generated/source_census.jsonl',raw_pilot='generated/pilot/',numerical_credit=0,not_pooled=True))
 checkpoint('boundary_repair1',status='PASS')
if __name__=='__main__':run()
