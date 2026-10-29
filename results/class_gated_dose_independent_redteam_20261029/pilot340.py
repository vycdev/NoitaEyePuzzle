#!/usr/bin/env python3
import json,time
import runner340 as R

def main():
 R.clock('pilot start'); b=json.loads((R.P/'BARRIER.json').read_text());e=json.loads((R.P/'BARRIER_EXTRA.json').read_text());assert b['status']==e['status']=='PASS';assert b['missing_duplicate_semantic_dose_guard_rejected']
 ids=R.balanced(340010000,4);start=time.monotonic();dest=R.G/'pilot';p=R.export(dest,ids,'pilot340');R.process(p,ids,dest);duration=time.monotonic()-start
 # Four complete 16-group export/replay passes plus an original-input measurement,
 # conservatively rounded up to five full cohort equivalents; 2x safety factor.
 forecast=duration*(16/4)*5*2;now=R.clock('pilot checkpoint');remaining=(10800-1200)-(time.time()-R.START.timestamp());assert forecast<remaining, (forecast,remaining)
 R.write(R.P/'PILOT.json',{'status':'PASS','groups':ids,'english':2,'finnish':2,'records':48,'runtime_seconds':duration,'forecast_seconds_2x':forecast,'remaining_before_delivery_reserve':remaining,'forecast_basis':'five 16-group complete equivalents at twice the measured four-group export plus finalizer cost','sensitivity':'pre-pilot production barrier physically replayed 13 and broken output; guarded emission and wrong action rejected','not_power_or_significance_test':True})
if __name__=='__main__':main()
