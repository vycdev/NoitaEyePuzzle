"""Two fresh engineering parents plus eight nulls, using unchanged947 science."""
from b2e964_own import *
setup()
from b2e964_eye import execute,search,SEEDS
from b2e964_recount import search_audit

def build():
 checkpoint('B2_runner_build_before');tic=time.monotonic()
 from b2e964_stage import provision
 provision()
 from a27_speed946_runtime import ensure
 ensure(read(ROOT/'results/a27_speed_20261102/GATE_CONFIG_B2.json'))
 for name in ['null759','detect759']:assert sha(ROOT/f'scripts/a27_eye947_{name}.cpp')==sha(ROOT/f'scripts/a30_speed942_{name}.cpp')
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/a27_eye947_null759.cpp'),str(ROOT/'scripts/a27_eye947_detect759.cpp'),'-o',str(G/'null759.dylib')],check=True)
 save(R/'NULL_BUILD.json',dict(binary_sha256=sha(G/'null759.dylib'),source_hashes={n:sha(ROOT/'scripts'/n)for n in ['a27_eye947_null759.cpp','a27_eye947_detect759.cpp']}));charge('B2_runner_build',time.monotonic()-tic);checkpoint('B2_runner_build_complete')

def validate():
 checkpoint('B2_runner_validation_before');tic=time.monotonic()
 import b2e964_own as own
 own.operation_start=tic
 from a27_speed946_common import sample
 from a27_speed946_filler import natural
 from a27_speed946_collect import physical
 rows=[]
 for i,bid in enumerate([580,700]):
  seed=964801000+i*100;key=sample(27,seed+1);pt=natural(27,bid,seed)['plaintext'];parent=physical(pt,key,'B2');base=G/f'standin_B2_{i}'
  save(base/'TRUTH.json',dict(seed=seed,book=bid,key=key,plaintext=pt));save(base/'PARENT.json',dict(ciphertext=parent));result=execute('B2',parent,base)
  scans={name:search_audit(base/f'{name}_SEARCH','B2')for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']if(base/f'{name}_SEARCH/OUTPUT.json').exists()}
  out=read(base/'PARENT_SEARCH/OUTPUT.json')if(base/'PARENT_SEARCH/OUTPUT.json').exists()else dict(hits=[])
  correct=sum(x==y for x,y in zip(sum(out['hits'][0]['plaintext'],[]),sum(pt,[])))if out['hits']else 0
  passed=correct==1027 and result['null_counts']==[0]*4 and len(scans)==5 and all(x['complete']for x in scans.values())
  rows.append(dict(seed=seed,key_seed=seed+1,book=bid,correct=correct,result=result,searches=scans,passed=passed));save(R/'RUNNER_VALIDATION_B2_PROGRESS.json',dict(rows=rows))
 z=dict(label='RUNNER_VALIDATED'if all(x['passed']for x in rows)else'FAILED_CONTROL',rows=rows,not_gate_credit=True,runner_math_unchanged=True);save(R/'RUNNER_VALIDATION_B2.json',z);charge('B2_runner_validation',time.monotonic()-tic);checkpoint('B2_runner_validation_complete',label=z['label'])
if __name__=='__main__':{'build':build,'validate':validate}[sys.argv[1]]()
