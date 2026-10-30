from common701 import *
from runner731 import ARMS
clock('main_plan_before');ids=balanced(731200000,512);slow=ids[:16];replay=ids[:8]
assert len(set(ids))==512 and len(set(slow))==16 and len(set(replay))==8
assert collections.Counter('en' if t%9<3 else 'fi' for t in ids)=={'en':256,'fi':256}
assert set(t%9 for t in slow)==set(range(9)) and collections.Counter('en' if t%9<3 else 'fi' for t in slow)=={'en':8,'fi':8}
assert collections.Counter('en' if t%9<3 else 'fi' for t in replay)=={'en':4,'fi':4}
assert all(t in ids[:128] for t in slow)
save('MAIN_AUDIT_PLAN.json',dict(slow_ids=slow,replay_ids=replay,null_ids=ids[:128],selection='first balanced allocated IDs, all nine books covered by 16, selected before main outcomes'))
p=load(D/'PILOT_CHECKPOINT.json');timing=load(G/'pilot/packets.jsonl.TIMING.json');audit=load(D/'PILOT_AUDIT.json');estimate=timing['source_seconds']*16+timing['original_seconds']*16+timing['null_seconds']*4+p['seconds']['measure_and_replay']*10+audit['literal']['seconds']*16+80+100
now=dt.datetime.now(dt.timezone.utc);remain=CAP-(now-START).total_seconds();assert 2*estimate+RESERVE<remain,(estimate,remain)
save('FORECAST.json',dict(pilot_components=timing,measurement=p['seconds']['measure_and_replay'],literal_one_block=audit['literal']['seconds'],main_and_validation_estimate_seconds=estimate,double_plus_reserve_seconds=2*estimate+RESERVE,remaining_seconds=remain,rule='twice complete component-scaled forecast plus 1200 seconds must fit; no outcome-based selection'))
files=[p for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','MAIN_AUDIT_PLAN.json','FORECAST.json')]
save('MAIN_CODE_FREEZE.json',dict(utc=now.isoformat(),pins=[pin(p) for p in files],arms=ARMS,n=512,null_n=128,pilot_base=731100000,main_base=731200000,compatibility='45 <= median S2 <= 95 and paired median J difference >= -10',S2='lags 1..32',no_selection=True))
clock('main_plan_checkpoint');print('forecast',estimate,'double plus reserve',2*estimate+RESERVE,'remaining',remain)
