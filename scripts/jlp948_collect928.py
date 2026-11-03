"""Execute unchanged928 collector with its utility temporary path relocated."""
import importlib.util,sys,runpy,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
pins=json.loads((ROOT/'results/joint_labelprop_20261102/STAGE_G/COLLECTOR_RUNTIME_PINS.json').read_text())['files']
for name in ['scripts/b2_gate_collect928.py','scripts/b2_support928.py']:
 assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==pins[name],('ORIGINAL928PIN',name)
path=ROOT/'scripts/b2_support928.py';source=path.read_text();old="G = R / 'generated'";new="G = ROOT / 'results/joint_labelprop_20261102/generated/COLLECTOR928'";assert source.count(old)==1
spec=importlib.util.spec_from_file_location('b2_support928',path);module=importlib.util.module_from_spec(spec);sys.modules['b2_support928']=module;exec(compile(source.replace(old,new),str(path),'exec'),module.__dict__)
runpy.run_path(str(ROOT/'scripts/b2_gate_collect928.py'),run_name='__main__')
