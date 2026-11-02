"""Task-owned paths for byte-copied917 source/scorer routines."""
from a27_speed946_common import *
import types
import numpy as np
O=G/'books';D904=G;S=G
RULE=read(R/'READABILITY_FREEZE.json')['rules']['27']
SETS={27:{'T':[11,84],'C':[98,2701,345],'H':[174,768],'P':[1661,219]}}
def sequence(text,A):return np.fromiter(map({c:i for i,c in enumerate(alphabet(A))}.get,text),np.int32)
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
