"""Prepare owned copies only; build/test invoked only after main cells labeled."""
from dnam961_common import *

def author():
 for flavor,old in [('frame','frame950'),('name','naming951')]:
  s=(ROOT/f'scripts/{old}_common.py').read_text()
  # Keep exact framing/rank/menu helpers; replace owned paths and accounting.
  begin=s.index('ROOT=');end=s.index('\nSTART=',begin)
  s=s[:begin]+f"ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/deck_naming_961_20261103/T2/{flavor}';G=ROOT/'results/deck_naming_961_20261103/generated/t2/{flavor}'"+s[end:]
  a=s.index('START=');b=s.index('\nfor k in',a);s=s[:a]+"START=datetime.datetime.fromisoformat('2026-11-03T04:25:06+00:00')"+s[b:]
  # Original clock/charge functions not used: delegate to owner-aware task clocks.
  s+='\nfrom dnam961_common import clock,charge,used\n'
  (ROOT/f'scripts/dnam961_t2_{flavor}common.py').write_text(s)
  for piece in ['native.py','model.py','engine.cpp','independent.cpp']:
   src=ROOT/f'scripts/{old}_{piece}';dst=ROOT/f'scripts/dnam961_t2_{flavor}_{piece}'
   s=src.read_text().replace('from '+old+'_common import *',f'from dnam961_t2_{flavor}common import *')
   dst.write_text(s)
 s=(ROOT/'scripts/frame950_v3.py').read_text().replace('from frame950_common import *','from dnam961_t2_framecommon import *');(ROOT/'scripts/dnam961_t2_v3.py').write_text(s)
if __name__=='__main__':author()
