"""Redirect inherited topology lookup to an allowed historical synthetic source.

Installed before any research imports; never opens the inherited INPUT receipt.
"""
import builtins,io,json,os,atexit
from pathlib import Path
from itertools import combinations
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
def install():
 original=builtins.open;originalio=io.open
 synthetic=ROOT/'results/k0_lawful_support_parity_20261102/generated/main/part0/sources.jsonl'
 with original(synthetic) as f:pt=json.loads(next(f))['pt']
 tree=[[i,j,next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(len(pt[i]),len(pt[j])))] for i,j in combinations(range(9),2)]
 replacement=json.dumps(dict(fork_pairs=tree)).encode();redirect=ROOT/'results/eye_map_source_20261030/INPUT.json';redirects=[]
 allowed={str(ROOT/p) for p in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']}
 def wrapped(opener):
  def call(file,mode='r',*args,**kwargs):
   if isinstance(file,(str,bytes,os.PathLike)):
    p=os.path.abspath(os.fsdecode(file));reading='r' in mode or '+' in mode
    if reading:
     if '/scratch/' in p or p.endswith('/data/derived/messages.json'):raise PermissionError('forbidden research input '+p)
     if p==str(redirect):
      redirects.append(p);return io.BytesIO(replacement) if 'b' in mode else io.StringIO(replacement.decode())
     if (Path(p).name.startswith('EYE_') or Path(p).name in ['MAPS.json']) and p not in allowed:raise PermissionError('Eye receipt outside four allowed paths '+p)
   return opener(file,mode,*args,**kwargs)
  return call
 builtins.open=wrapped(original);io.open=wrapped(originalio)
 def finish():
  path=G/f'input_scope_{os.getpid()}.json'
  with original(path,'w') as f:json.dump(dict(pid=os.getpid(),synthetic_prefix_source=str(synthetic.relative_to(ROOT)),redirects=redirects,forbidden_raw_reads=0),f,sort_keys=True)
 atexit.register(finish)
