from common750 import *
p=P/'geometry750.py';s=p.read_text().replace('   for a,b in BINS:\n    target=', '   for a,b in [*BINS,(65,1027)]:\n    target=');p.write_text(s)
# Keep explicit audit of pre-cipher control-source setup revisions. No screen drawn.
x=load(P/'REPAIRS.json');x['preblock_no_value'].append(dict(reason='Control placement assembly: include expanded sites beyond lag64 in a tail bin when deranging, so PERMUTED preserves its full intended per-pair quotas before closure. Main primary placement is unchanged; no screen values exist.'));save('REPAIRS.json',x)
from geometry750 import plan
x=load(P/'PLACEMENTS.json');x['plans']=[plan('R0')]+[plan(w) for w in (0,1,2,4,8,16)]+[plan(w,'PERMUTED') for w in (0,4)];x['permuted_rule']+=' Expanded sites beyond64 use a separate65-to-end tail bin.';save('PLACEMENTS.json',x)
