from fs1182_common import *
import ortools
write(R/'DEPENDENCIES1182.json',dict(Python=sys.version,ortools=ortools.__version__,copied_sources=[pin(ROOT/p) for p in ['scripts/m102_1181_admission_v3.py','scripts/m102_1181_physical.py','scripts/m74g_1014_v3.py','scripts/sd1151_common.py']],solver_threads=1))
assert child('scripts/fs1182_readability.py',[],30,'readability_prepare')['reason']=='EXIT'
subprocess.run([PY,'scripts/fs1182_census.py'],check=True)
subprocess.run([PY,'scripts/fs1182_stage3.py'],check=True)
subprocess.run([PY,'scripts/fs1182_stage4.py'],check=True)
subprocess.run([PY,'scripts/fs1182_replay.py'],check=True)
