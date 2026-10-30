import time,json,hashlib
from pipeline import *
clock('freeze_start')
paths=[HERE/'replay.py',HERE/'pipeline.py',HERE/'census.cpp',CELLS,BOOKS]
save(HERE/'FREEZE.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'scope':'32 keys; 9 books; natural, absorbed and uniform; 32 lags; equal books/language then equal languages','pilot':'first C83 and D83 cells, first EN and FI books, including per-book integer census, exact uniform transfer, serialization','forecast':'twice projected remaining census and independent rebuild plus 1200 seconds delivery, within 10800 seconds from 06:15:44 UTC','sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}})
clock('pilot_start'); start=time.monotonic();out=[]
for lang,A in [('en',27),('fi',30)]:
 b=next(x for x in BOOK if x['language']==lang); cells=[next(c for c in CEL if c['A']==A and c['group']==g) for g in ['C83','D83']];t=time.monotonic();z=run(b,cells,G/f"pilot{b['book']}.json");dur=time.monotonic()-t;t=time.monotonic();us=[uniform(c,b['histogram']) for c in cells];ud=time.monotonic()-t;out.append({'book':b['book'],'language':lang,'pairs':z['pairs'],'keys':2,'census_seconds':dur,'uniform_seconds':ud,'uniform_serialization_bytes':len(json.dumps([[str(v) for v in u] for u in us]))})
elapsed=time.monotonic()-start; weighted=sum(b['eligible_fork_pairs']*16 for b in BOOK); speeds=[x['pairs']*2/x['census_seconds'] for x in out];forecast=2*weighted/min(speeds)+2*sum(x['uniform_seconds'] for x in out)*8*9/2+1200; remaining=10800-(time.time()-time.mktime(time.strptime('2026-10-30 06:15:44','%Y-%m-%d %H:%M:%S'))+time.timezone);ok=forecast<remaining
save(HERE/'PILOT.json',{'rows':out,'elapsed':elapsed,'key_pairs_total':weighted,'conservative_pair_key_rate':min(speeds),'forecast_seconds':forecast,'remaining_seconds':remaining,'verdict':'PASS' if ok else 'INFEASIBLE_FORECAST'});clock('pilot_checkpoint');print(json.dumps(json.loads((HERE/'PILOT.json').read_text()),indent=2))
