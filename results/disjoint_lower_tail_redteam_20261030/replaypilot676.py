import time
import run652
from rebuild676 import clock,save
clock('pilot_seed_before');out={}
for s in ('582','597','598','632'):
 t=time.monotonic();packets=run652.replay(s,4,'pilot676');out[s]={'packets':len(packets),'seconds_including_setup':time.monotonic()-t}
save('PILOT_SEED_TIMINGS.json',out);clock('pilot_seed_checkpoint')
