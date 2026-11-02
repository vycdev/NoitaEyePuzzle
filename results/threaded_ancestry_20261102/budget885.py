from common885 import *
clock('census_final_budget_before')
clocks=[json.loads(l)for l in(D/'CLOCK.jsonl').open()]
start=next(datetime.datetime.fromisoformat(r['utc'])for r in clocks if r['stage']=='census_main_before')
end=max(datetime.datetime.fromisoformat(r['utc'])for r in clocks if r['stage']in ['census_complete','null_repair_complete'])
main=(end-start).total_seconds()
write(D/'CENSUS_FINAL_BUDGET.json',dict(main_seconds=main,logical_census_main_union_window_seconds=main,main_limit=1800,passed=main<1800,concurrent_numerical_workers_max=2,original=read(D/'CENSUS_COMPLETE_CHECKPOINT.json'),null_repair=read(D/'NULL_REPAIR.json')['seconds']))
assert main<1800,'census final corrected window exceeds30m'
checkpoint('census_final_budget_complete',main_seconds=main)
