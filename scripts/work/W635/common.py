"""Use W619 functions with only static geometry and local build paths."""
import hashlib, sys, types
from pathlib import Path
sys.path.insert(0,'scripts/work/W589')
import verse, unique

OUT=Path('results/work/W635')
TMP=Path('generated/work_W635')

def adapt(name):
    path=Path('scripts/work/W619')/(name+'.py')
    src=path.read_text().replace('generated/work_W619','generated/work_W635')
    if name=='transfer':
        # No atlas access. W619 SPANS already contains the frozen mask.
        src=src[:src.index('def masks()')]+'''F=[[j for a,b in s for j in range(a,b)] for s in SPANS]
'''+src[src.index('LIB='):]
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(compile(src,str(path), 'exec'),mod.__dict__)
    return mod

t=adapt('transfer')
t.digest=lambda tag,i:hashlib.sha256(f'W635|{tag}|{i}'.encode()).digest()
lit=adapt('literal')
rep=adapt('replay')
rep.seed=lambda tag,i:int(hashlib.sha256(('W635|%s|%d'%(tag,i)).encode()).hexdigest(),16)
assert sum(map(len,t.F))==448
CELLS=['EN-cycle','EN-iid','FI-cycle','FI-iid']
