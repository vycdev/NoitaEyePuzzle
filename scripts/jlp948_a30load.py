"""Load unchanged942 utilities with ONLY its generated-path literal relocated."""
import importlib.util,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def bootstrap():
 name='a30_speed942_common'
 if name in sys.modules:return sys.modules[name]
 path=ROOT/'scripts/a30_speed942_common.py';source=path.read_text();old="G=R/'generated'";new="G=ROOT/'results/joint_labelprop_20261102/generated/L1_RUNTIME'";assert source.count(old)==1
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(source.replace(old,new),str(path),'exec'),module.__dict__)
 return module
