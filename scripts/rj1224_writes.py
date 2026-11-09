"""Closeout metadata writer: atomic temporary files stay in the owned G/tmp."""
import os
import sys
import json
import tempfile
from pathlib import Path
import rj1224_common as common
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    q=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline='\n',prefix='json_',suffix='.tmp',dir=common.G/'tmp',delete=False) as f:
            q=Path(f.name);f.write(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
        os.replace(q,p)
    finally:
        if q is not None and q.exists():q.unlink()
def install(namespace):
    old=common.write
    for module in list(sys.modules.values()):
        if getattr(module,'__name__','').startswith('rj1224_') and getattr(module,'write',None) is old:module.write=write
    namespace['write']=write
