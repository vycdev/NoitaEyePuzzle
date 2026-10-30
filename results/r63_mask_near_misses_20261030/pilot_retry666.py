"""Pilot rerun after the documented fixed-cost forecasting bug."""
import time,json
import census666 as c
import consumer666 as independent

def timed(fn):
 t=time.monotonic();x=fn();return x,time.monotonic()-t

def main():
 remaining=c.stamp('pilot_rerun_before');start=time.monotonic()
 (jobs,ids),allocation_time=timed(c.allocation);freeze=json.loads((c.D/'VALIDATION_FREEZE.json').read_text());wanted=freeze['pilot_trials'];meta,meta_time=timed(c.loadmeta)
 ps,read_time=timed(lambda:c.read_selected(set(wanted)))
 n,physical_time=timed(lambda:c.verify_selected(ps,ids,wanted,meta));assert n==28
 rs,scan_time=timed(lambda:[c.packrow(p,meta[p['id'],p['trial']]) for p in ps]);c.dump_rows(c.G/'pilot_retry_scans.jsonl',rs)
 _,tables_time=timed(lambda:c.output(list(c.lines(c.G/'pilot_retry_scans.jsonl')),c.G/'pilot_retry_tables'))
 _,consumer_time=timed(lambda:independent.main(c.G/'pilot_retry_scans.jsonl',c.G/'pilot_retry_tables',c.G/'pilot_retry_independent'))
 packets,replay_time=timed(lambda:c.replay(jobs,wanted,ps,'pilot_retry_replay'));assert packets==28
 control=json.loads((c.D/'ADDITIONAL_CONTROLS.json').read_text());assert control['status']=='PASS'
 # The full-control duration includes two full allocations and two independent consumers.
 estimate=2*read_time+meta_time+allocation_time+scan_time*16384/n+4*physical_time+2*replay_time+control['seconds']+30
 remaining=c.stamp('pilot_rerun_checkpoint');forecast=2*estimate+1200
 result={'status':'PASS' if forecast<5400 and forecast<remaining else 'STOP_RUNTIME','times_seconds':{'allocation':allocation_time,'metadata':meta_time,'read_full_file_selection':read_time,'physical_and_null_four_blocks':physical_time,'scan_28':scan_time,'pilot_tables':tables_time,'independent_pilot_consumer':consumer_time,'regenerate_four_blocks':replay_time,'full_instrument_control':control['seconds'],'elapsed':time.monotonic()-start},'complete_forecast_seconds':estimate,'twice_forecast_plus_delivery_seconds':forecast,'remaining_seconds':remaining,'packets':n,'balanced_blocks':wanted,'first_pilot_receipt_preserved':True}
 c.write(c.D/'PILOT_RERUN.json',result)
 if result['status']!='PASS':raise RuntimeError('pilot rerun stop')
if __name__=='__main__':main()
