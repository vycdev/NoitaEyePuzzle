import itertools, json, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import lazy_solver as lazy
import original_solver as orig

def literal(indices, positions, width, body_length, source_length, max_width):
    if not indices or not positions:return False
    rem=body_length-indices[-1]-1
    for chain in itertools.combinations(positions,len(indices)):
        if chain[0] < indices[0]: continue
        good=True
        for a,b,pa,pb in zip(indices,indices[1:],chain,chain[1:]):
            gap=b-a-1
            delta=pb-pa
            if not width+gap <= delta <= width+max_width*gap:
                good=False;break
        if good and chain[-1]+width+rem<=source_length:return True
    return False

start=time.monotonic(); cases=0; forced=0; caps=0
for source_len in range(9):
  for max_width in range(1,4):
    possible=range(max(0,source_len-max_width+1))
    for body_len in range(1,6):
      for mask in range(1,1<<body_len):
        indices=[i for i in range(body_len) if mask>>i&1]
        for pmask in range(1,1<<len(possible)):
          positions=[possible[i] for i in range(len(possible)) if pmask>>i&1]
          a=lazy.chain_possible(indices,positions,1,body_len,source_len,max_width)
          b=orig.chain_possible(indices,positions,1,body_len,source_len,max_width)
          c=literal(indices,positions,1,body_len,source_len,max_width)
          d=lazy.chain_possible(indices,positions,1,body_len,source_len,max_width,force_fallback=True)
          if a!=b or b!=c or c!=d: raise SystemExit(f'MISMATCH {source_len=} {max_width=} {body_len=} {indices=} {positions=} {a=} {b=} {c=} {d=}')
          cases+=1; forced+=1
print(json.dumps({'status':'PASS','cases':cases,'forced_fallback_cases':forced,'elapsed_seconds':time.monotonic()-start},sort_keys=True),flush=True)
