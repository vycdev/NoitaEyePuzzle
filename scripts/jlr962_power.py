"""Three complete easy power checks, with independent native witness replay."""
from jlr962_run import *
import jlr962_independent as I

def run():
 clock('formal_power_before');rows=[]
 for j,name in enumerate(['plant0','plant1','null']):
  p=read(G/'inputs'/f'{name}.json');t=read(G/'answers'/f'{name}.json');k=t['key'];p['fixed']=dict(D=k['D'],actions_partial={str(a):maps(k)[a*83:(a+1)*83]for a in range(27)},relative_read=[(x-k['read'][0])%83 for x in k['read']]);p['forecast']=dict(seed=962610000+j,cube_cap=1,calibration=True)
  r=call('power_'+name,p,120);charge(r['tag'],r['seconds']);z=read(r['output']['path']);assert z.get('finished'),'easy power instance failed to finish';assert len(z['sample'])==4 and len(z['full'])==83
  verified=0
  for op in (G/'native_calibration').glob(name+'_full_*.json'):
   out=read(op)
   if out['status']!='SAT':continue
   origin=int(op.stem.rsplit('_',1)[1]);key=dict(k,D=out['D'],read=[(origin+x)%83 for x in p['fixed']['relative_read']]);assert I.physical(key,out['plaintext'])==p['cipher'];verified+=1
  assert verified>=1;r.update(factor_error=z['factor_error'],sampled_work_fraction=z['sampled_measured_work_fraction'],calibrated=z['calibrated'],independently_verified_witnesses=verified,measured_full_seconds=z['measured_full_seconds'],forecast=z['forecast']);rows.append(r);write(D/'POWER_PROGRESS.json',dict(rows=rows));print(canon(r),flush=True)
 engineering=read(D/'CALIBRATION.json') if (D/'CALIBRATION.json').exists()else{};write(D/'CALIBRATION_ENGINEERING.json',engineering)
 label='CALIBRATED' if all(r['calibrated']for r in rows) else 'FORECAST_UNRELIABLE'
 write(D/'CALIBRATION.json',dict(label='FORECAST_UNRELIABLE',easy_native_power_label=label,easy_instances_completed=3,rows=rows,engineering=engineering,reason='Generic partial-label SMT calibration was capped; easier native supplied-component timing cannot establish reliability for generic unknown-bank SMT arms. No FITS claim or gate request.'))
 clock('stage1_complete',label='FORECAST_UNRELIABLE');write(D/'STAGE1_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),label='FORECAST_UNRELIABLE',machine_seconds=used(),three_complete_easy_power_checks=True))
if __name__=='__main__':run()
