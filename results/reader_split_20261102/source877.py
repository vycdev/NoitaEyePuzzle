"""Unmodified 870 source stack, storage redirected before execution."""
from common877 import *
import builtins,io
_original=builtins.open;_originalio=io.open
LANE=Path('/Users/vycdev/code/NoitaEyePuzzle')
_SYN=LANE/'results/k0_arc_bridge_20261102/generated/main/part0/sources.jsonl'
with _original(_SYN)as f:_pt=json.loads(next(f))['pt']
_tree=[[i,j,next((t for t,(a,b)in enumerate(zip(_pt[i],_pt[j]))if a!=b),min(len(_pt[i]),len(_pt[j])))]for i,j in itertools.combinations(range(9),2)]
_replacement=json.dumps(dict(fork_pairs=_tree));_reads=set()
def wrap(fn):
 def call(file,mode='r',*args,**kw):
  if isinstance(file,(str,bytes,os.PathLike))and ('r'in mode or '+'in mode):
   p=Path(os.path.abspath(os.fsdecode(file)))
   if '/scratch/'in str(p)or str(p).endswith('/data/derived/messages.json'):raise PermissionError('raw/private forbidden')
   if p==ROOT/'results/eye_map_source_20261030/INPUT.json':return io.BytesIO(_replacement.encode())if'b'in mode else io.StringIO(_replacement)
   if not p.exists()and '/generated/'in str(p)and str(p).startswith(str(ROOT)):
    q=LANE/p.relative_to(ROOT)
    if q.exists():p=q;file=p
   _reads.add(str(p))
  return fn(file,mode,*args,**kw)
 return call
builtins.open=wrap(_original);io.open=wrap(_originalio)
for name in ['core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib']:
 p=G/name
 if not p.exists():p.symlink_to(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/slip_twin_text_20261031/generated')/name)
p=G/'independent784_repaired.dylib'
if not p.exists():p.symlink_to(LANE/'results/arc_parity_20261101/generated/independent784_repaired.dylib')
C870=relocated('common870',ROOT/'results/k0_arc_bridge_20261102/common870.py')
C870.G=G;C870.D=D;C870.START=START.isoformat()
A870=relocated('adapter870',ROOT/'results/k0_arc_bridge_20261102/adapter870.py')
B=A870.B782;T=A870.T
import common877 as C877
C877.START=datetime.datetime.fromisoformat('2026-11-02T03:38:09+00:00')
START=C877.START
# Historical modules use their own clocks, but source generation has no clock side effects.
def source(t,i,kind):
 s=B.source782(t,i,'IRREG_SB3L'if kind=='SB3L'else'K0_FSL')
 assert T.no24(s['pt'])is None,'fresh source violates no24';return s
if __name__=='__main__':
 checkpoint('source_smoke_before')
 for i in range(2):
  for kind in ['FSL','SB3L']:
   s=source(877000000+i,i,kind);print(kind,i,s['A'],s['language'],s['source_hash'],flush=True)
 write(D/'SOURCE_IMPORTS.json',dict(reads=sorted(_reads),prefix_source=str(_SYN),raw_eye_reads=0));checkpoint('source_smoke_complete')
