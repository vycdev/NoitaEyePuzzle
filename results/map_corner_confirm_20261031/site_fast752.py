from core752 import *
import site752 as T
from native752 import fast
assert load(P/'NATIVE_CLOSURE_CONTROL.json')['status']=='PASS'
assert (P/'SITE_POWER.json').exists(),'original Python power check must finish before reuse'
old=T.closure_stats
T.closure_stats=lambda sites,es=ES,detail=False:old(sites,es,detail) if detail else fast(sites,es)
T.power_check=lambda:load(P/'SITE_POWER.json')
# Saved power values and selected statistic remain identical; only exact graph arithmetic is accelerated.
r=load(P/'REPAIRS.json');r['preblock_no_value'].append('Stage1 Python closure was slow; after its original128-block powercheck completed, own process stopped before any nullcomparison was published. Exact compiled closure passes128 full/halfmap controls; saved power reused and same10000 seeded draws/scopes run through equal arithmetic. No value or threshold changed.');save('REPAIRS.json',r);seal()
T.site_stage()
# Charge the whole original Stage1 interval, including power and implementation work.
first=next(json.loads(l) for l in (P/'CLOCK.jsonl').read_text().splitlines() if json.loads(l)['stage']=='stage1_before');z=load(P/'STAGE1_CHECKPOINT.json');z['seconds_including_original_power_and_optimization']=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(first['utc'])).total_seconds();assert z['seconds_including_original_power_and_optimization']<=1800;save('STAGE1_CHECKPOINT.json',z)
