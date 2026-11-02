"""Delivery-only prose spacing and links;no row or decision changes."""
from common879 import *
import re
for path in [ROOT/'notes/NAMING_WINDOW_20261102.md',ROOT/'notes/pending/step879_IDEAS_ROWS.md']:
 text=path.read_text();out=[]
 for line in text.splitlines():
  if not line.startswith('|'):
   line=line.replace('power is.64, below.80','power is 0.64, below 0.80')
   line=re.sub(r'(?<!CMm)(?<=[a-z])(?=\d)',' ',line)
   line=re.sub(r'(?<![\w\d])\.(\d+)',r'0.\1',line)
   line=line.replace('splitmix 64','splitmix64')
   line=line.replace('2gap 2+gap 3','2 × gap2 + gap3').replace('Part B powers both pass','Both Part B power checks pass')
   for name in ['LAW_GUARD_RATES.json','FIRST_BIN_DIAGNOSTIC.json','TIMING.json','SINGLE_PACKET_SHARES.json','ALL_NINE_CYCLE_AUDIT.json','DECISION_REBUILD.json']:
    line=line.replace('in'+name,'in '+name).replace('by'+name,'by '+name)
    # These names were bare; existing Markdown links to other receipts stay intact.
    line=line.replace(name,f'[{name}](../results/naming_window_20261102/{name})')
  out.append(line)
 path.write_text('\n'.join(out)+'\n')
checkpoint('delivery_format_complete')
