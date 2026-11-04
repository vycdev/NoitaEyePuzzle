import sys;sys.dont_write_bytecode=True
from cl1035_common import *
# Presentation-only packaging; full roots stay in authenticated generated storage.
p=R/'LADDER1035.json'
if p.exists():
 x=read(p)
 if any('root_stats'in g['summary']for g in x.get('grades',[])):
  full=G/'LADDER_FULL_DETAILS1035.json';full.write_bytes(p.read_bytes())
  for g in x['grades']:
   g['summary'].pop('root_stats',None)
  x['full_details']=pin(full);write(p,x)
 print('COMPACT_LADDER',p.stat().st_size,flush=True)
