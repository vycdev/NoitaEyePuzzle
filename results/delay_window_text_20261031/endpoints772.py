print('772_ENDPOINT_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
clock('endpoint_audit_before');native();seen=collections.Counter();bad=[]
for q in rows(G/'main/packets.jsonl'):
 _,hs,n=R.detect(q['S']);by=collections.defaultdict(list)
 for h in hs[:n]:by[h.i,h.j,h.d].append((h.s,h.t))
 strict=touch=0
 for spans in by.values():
  for inclusive in [False,True]:
   last=None;count=0
   for s,e in sorted(spans):
    if last is not None and(s<=last if inclusive else s<last):last=max(last,e)
    else:last=e;count+=1
   if inclusive:touch+=count
   else:strict+=count
 seen[q['id']]+=1
 if strict!=touch:bad.append(dict(trial=q['trial'],id=q['id'],strict=strict,touching=touch))
save('ENDPOINT_CONVENTION_AUDIT.json',dict(classification='LATE_DESCRIPTIVE',input_counts=dict(seen),differences=bad,all_identical=not bad,convention='Frozen merger joins touching intervals as well as overlaps; independently audit strict half-open overlap to expose any difference. No primary gate uses this merged-window statistic.',no_primary_values_changed=True,clock=clock('endpoint_audit_complete')))
