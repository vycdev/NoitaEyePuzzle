from base775 import *
import stages775 as H
def pilot(slot):
 assert all(x['status']=='PASS'for x in read(D/'SOURCE_AUDIT.json')['cells'].values())
 checklist=read(D/'CONTROL_CHECKLIST.json');assert all(x['status']=='DONE'and(D/x['receipt']).exists()for x in checklist['controls'])
 assert read(D/'FINALIZER_REHEARSAL.json')['all_pass']and read(D/'FAULTY_CONSUMERS.json')['all_pass']
 if slot==0:save('SCIENCE_FREEZE.json',dict(before_first_cipher_cohort=True,utc=clock('stage3_before')['utc'],code={p.name:sha(p)for p in D.glob('*.py')},reference_pins_hash=sha(D/'PINS.json'),checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),source_audit_hash=sha(D/'SOURCE_AUDIT.json'),null_channel='unchanged759; parent packet hash',ledger_path=str(D/'CONTROL_LEDGER.json')))
 return H.run_cohort('pilot',slot,256,256,0,64,775100000)
def allocation():
 clock('stage4_allocation_before');f=read(D/'FORECAST.json');remaining=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1500-1200
 # The actual measured forecast, without the extra factor of two used in772.
 n,small,rep=8192,4096,2048;steps=[];forecast=f['forecast_seconds']
 if forecast>remaining:
  rep=0;steps.append('report-only NOT_RUN');forecast*=40960/45056
 if forecast>remaining:
  small=3072;steps.append('small cells3072');forecast*=38912/40960
 if forecast>remaining:
  n=6144;steps.append('large cells6144');forecast*=30720/38912
 assert forecast<=remaining,'measured time cannot accommodate minimum authorized census'
 save('MAIN_ALLOCATION.json',dict(n=n,small_n=small,report_n=rep,null_n=n,steps=steps,forecast_seconds=forecast,remaining_research_seconds_after_validation_and_delivery=remaining,measured_rate=f['blocks_per_second'],doubled_forecast=False))
 print(canon(read(D/'MAIN_ALLOCATION.json')),flush=True);checkpoint('stage4_allocation');return dict(n=n,small_n=small,report_n=rep)
def main(slot):
 a=read(D/'MAIN_ALLOCATION.json');assert state()['instrument'];return H.run_cohort('main',slot,a['n'],a['small_n'],a['report_n'],a['null_n'],775200000)
