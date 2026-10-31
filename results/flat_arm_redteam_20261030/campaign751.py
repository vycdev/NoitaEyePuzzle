from run751 import *
from power751 import compute

def main():
 clock('stage2_start');freeze_controls();save('FIRST_STAGE2_BLOCK.json',{'utc':clock('first_stage2_block')['utc'],'checklist_sha256':hashlib.sha256((D/'CONTROL_CHECKLIST.json').read_bytes()).hexdigest(),'sealed_control_ledger':hashlib.sha256((D/'CONTROL_LEDGER.json').read_bytes()).hexdigest()})
 start=time.monotonic();rs,z=stage('pilot',751200000,128,32);save('PILOT_BOOTSTRAP.json',bootstrap(rs));pilot_seconds=time.monotonic()-start
 c=z['comparisons'];inst={'total_K0_above_R63':c['K0:R_6_3/all']['total_above'],'C5_R63_above_K0':c['R_6_3:K0/all']['events']['C5']};inst['pass']=inst['total_K0_above_R63']['p']<.01 and inst['C5_R63_above_K0']['p']<.01;save('INSTRUMENT.json',inst)
 # Allocation is frozen from time alone, before power and main values.
 forecast=2*pilot_seconds*8+180;n=1024 if forecast<=3600 else 512;nulls=n//2;low_n=n
 lowtime=json.loads((D/'LOW_ALLOCATION_TIMING.json').read_text())['seconds_per_accepted'];remaining_low_budget=max(0,3600-2*pilot_seconds*(n/128)*.3-300)
 while low_n>128 and 2*lowtime*low_n>remaining_low_budget:low_n//=2
 allocation={'main_n':n,'nulls':nulls,'K0_LOW_n':low_n,'K0_LOW_nulls':min(nulls,low_n),'pilot_seconds':pilot_seconds,'doubled_full_forecast_plus180':forecast,'low_seconds_per_accepted':lowtime,'rule':'time only; global1024/512 then LOW only halving if acceptance forecast demands; no outcome selection'};save('ALLOCATION.json',allocation)
 power=compute(rs,n);seal_ledger(instrument=inst['pass'],powered=power['powered'],allocation=allocation,pilot_complete=True)
 clock('stage2_complete');clock('stage3_before');save('MAIN_FREEZE.json',{'allocation':allocation,'base':751300000,'utc':clock('main_frozen')['utc'],'protocol_hash':hashlib.sha256((D/'PROTOCOL.json').read_bytes()).hexdigest(),'source_hash':hashlib.sha256((ROOT/'results/sticky_class_dose_20261030/source748.cjs').read_bytes()).hexdigest(),'factory_hash':hashlib.sha256((D/'factory751.cjs').read_bytes()).hexdigest(),'instrument_pass':inst['pass'],'no_rare_event_gate':True})
 rs,z=stage('main',751300000,n,nulls,low_n);reps=bootstrap(rs);save('MAIN_BOOTSTRAP.json',reps);seal_ledger(complete=True,main_complete=True)
 labels=finalizer(z,ledger());save('FINAL_LABELS.json',labels);(D/'FINAL.md').write_text(renderer(z,labels));save('FINAL_STATE.json',{'labels':labels,'allocation':allocation,'raw_Eye_reads':0,'no_key_bits_removed':True,'readable_unknown_text':False});clock('stage3_complete');print(canon(labels),flush=True)
if __name__=='__main__':main()
