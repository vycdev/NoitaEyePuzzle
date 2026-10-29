"""Serial later reproduction; writes only ignored task-local generated files."""
import os,json,subprocess,time
from pathlib import Path
import runner
out=Path(__file__).resolve().parent
runner.START=time.time(); runner.P=out/'generated'; runner.P.mkdir(exist_ok=True)
assert runner.warmup()['exhaustive_banks']==7776
env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(runner.ROOT),UV_THREADPOOL_SIZE='1',TMPDIR=str(runner.P),XDG_CACHE_HOME=str(runner.P),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
data=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(out/'regenerate.cjs')],cwd=runner.ROOT,env=env,check=True,capture_output=True,text=True).stdout)
assert data['reads']==runner.read('AUTHENTICATION.json')['dependency_reads']
assert [x['authentication'] for x in data['rows']]==runner.read('AUTHENTICATION.json')['inputs']
rows=runner.run(data);(runner.P/'reproduction.json').write_text(json.dumps(rows,indent=2)+'\n')
