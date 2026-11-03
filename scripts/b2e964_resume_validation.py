"""Finish the preset engineering validation, reusing every sealed search."""
from b2e964_own import *
setup()
from b2e964_eye import execute
from b2e964_recount import search_audit
from a27_speed946_common import sample
from a27_speed946_filler import natural
from a27_speed946_collect import physical
checkpoint('B2_fixed_runner_validation_before');tic=time.monotonic()
import b2e964_own as own
own.operation_start=tic
rows=[]
for i,bid in enumerate([580,700]):
 seed=964801000+i*100;key=sample(27,seed+1);base=G/f'standin_B2_{i}'
 if(base/'RESULT.json').exists():
  truth=read(base/'TRUTH.json');assert truth['seed']==seed and truth['key']==key and truth['book']==bid;pt=truth['plaintext'];result=read(base/'RESULT.json');reused=True
 else:
  assert not(base/'RUN_STARTED.json').exists(),'No partial engineering search rerun'
  pt=natural(27,bid,seed)['plaintext'];parent=physical(pt,key,'B2');save(base/'TRUTH.json',dict(seed=seed,book=bid,key=key,plaintext=pt));save(base/'PARENT.json',dict(ciphertext=parent));result=execute('B2',parent,base);reused=False
 scans={name:search_audit(base/f'{name}_SEARCH','B2')for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']if(base/f'{name}_SEARCH/OUTPUT.json').exists()}
 out=read(base/'PARENT_SEARCH/OUTPUT.json')if(base/'PARENT_SEARCH/OUTPUT.json').exists()else dict(hits=[])
 correct=sum(x==y for x,y in zip(sum(out['hits'][0]['plaintext'],[]),sum(pt,[])))if out['hits']else 0
 passed=correct==1027 and result['null_counts']==[0]*4 and len(scans)==5 and all(x['complete']for x in scans.values())
 rows.append(dict(seed=seed,key_seed=seed+1,book=bid,correct=correct,result=result,searches=scans,passed=passed,sealed_search_reused=reused));save(R/'RUNNER_VALIDATION_B2_PROGRESS.json',dict(rows=rows));print(json.dumps(dict(parent=i,correct=correct,passed=passed,reused=reused)),flush=True)
z=dict(label='RUNNER_VALIDATED'if all(x['passed']for x in rows)else'FAILED_CONTROL',rows=rows,not_gate_credit=True,runner_math_unchanged=True,diagnostic_schema_repaired=True);save(R/'RUNNER_VALIDATION_B2.json',z);charge('B2_repaired_runner_validation',time.monotonic()-tic);checkpoint('B2_fixed_runner_validation_complete',label=z['label'])
