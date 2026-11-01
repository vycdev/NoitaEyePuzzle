print('786_RECONCILE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from reduce786 import ev

def run():
 clock('stage2_counter_reconciliation_before');counts=collections.defaultdict(lambda:dict(accepted=0,attempts=0,failures=0));langs=collections.defaultdict(lambda:dict(accepted=0,attempts=0,failures=0));seen=set();logs=[]
 for p in sorted(G.glob('census_*_*.jsonl')):
  if p.name.endswith('.attempts.jsonl'):continue
  ap=pathlib.Path(str(p)+'.attempts.jsonl')
  if ap.exists():rr=list(rows(ap));logs.append(dict(path=p.name,attempt_ledger=ap.name,rows=len(rr)))
  else:
   rr=[]
   for q in rows(p):
    for cell,s in q['sources'].items():rr.append(dict(index=q['index'],cell=cell,trial=s['trial'],accepted=ties(s['pt'])['no24']))
   logs.append(dict(path=p.name,attempt_ledger='pre-batching candidate packet replay',rows=len(rr)))
  for r in rr:
   key=r['cell'],r['index'],r['trial'];assert key not in seen,key;seen.add(key);c=counts[r['cell']];c['attempts']+=1;c['accepted']+=r['accepted'];c['failures']+=not r['accepted'];lc=langs[r['cell']+'/'+('en' if r['trial']%9<3 else 'fi')];lc['attempts']+=1;lc['accepted']+=r['accepted'];lc['failures']+=not r['accepted']
 assert {a:c['accepted'] for a,c in counts.items()}=={a:2048 for a in ['WP41','WF41','WP82','WF82','LP','LF']}
 for c in counts.values():c['failure_rate']=c['failures']/c['attempts'];c['failure_exact95']=ev(c['failures'],c['attempts'])
 for c in langs.values():c['failure_rate']=c['failures']/c['attempts'];c['failure_exact95']=ev(c['failures'],c['attempts'])
 original=read(D/'SOURCE_CENSUS.json');save('SOURCE_CENSUS_FINAL.json',dict(original,counts=dict(counts),filter_by_language=dict(langs),counter_scope='All serial constructor attempts, outer pre-batching candidates plus internal batched ledgers. Original SOURCE_CENSUS counts are outer callbacks only, not full source attempts. Retained source measurements are unchanged.'))
 save('BATCHING_EQUIVALENCE.json',dict(status='DONE',change='Group consecutive per-cell retry draws inside one serial Node process, retaining the original trial+=9 sequence and exact source.make law.',retained_source_row_hash=sha(G/'source_census_rows.jsonl'),retained_source_object_hash=sha(G/'source_census.jsonl'),all_attempt_keys_unique=len(seen),accepted_per_cell=2048,ledgers=logs,bookkeeping='Outer callback counts alone omit internal draws. Final source filter counts are rebuilt from every serialized attempt, without changing any retained source or measurement. No label has a source-failure limit.'))
 repairs=read(D/'REPAIRS.json');repairs.append(dict(type='BOOKKEEPING_PERFORMANCE',fix='Batch original source retries; reconstruct final filter counters from every original/internal attempt ledger.',retained_measurement_values_changed=False,late_count_reduction_only=True,clock=clock('batching_reconciliation')));save('REPAIRS.json',repairs)
 a=read(D/'ARITHMETIC.json');b=a['bits'];exactI=b['R41']+math.log2(83*41);save('ARITHMETIC_SUPPLEMENT.json',dict(I41_cyclic_bank_description_bits=exactI,I41_choices='83 maximal independent sets, each with41 choices of starting named reader; remaining reader order is cyclic, not41! arbitrary permutations.',I41_arbitrary_read_order_upper_bound=b['I41_with_bank_and_reader_order'],K41_frame_proxy_bits=b['K41_fixed_frame_proxy'],K41_free_common_fields_upper_bound=b['K0_common_key_upper_bound'],K41_qualification='Pinned factory has keyed S and read sites.4262.189 assumes these supplied/fixed;4920.079 adds an intentionally loose83! S and ordered reader injection upper bound. Seed support and recoverable entropy are not counted.',H82_not_built='No H82 unicity estimate exists for the literal law. Conditional-hole-law5976.962-bit arithmetic is an unrun alternative only.'))
 checkpoint('stage2_counter_reconciliation',status='DONE',counts=dict(counts))
if __name__=='__main__':run()
