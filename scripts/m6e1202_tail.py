"""Exposed fresh M1-6 R solve-time distribution, no Eye access."""
from m6e1202_research import *
def main():
 clock('stage4_start');worker_allowance('stage4');f=read(R/'DECODER_FREEZE1202.json');engine=f['engine'];cap=f['cap_seconds'];rows=[];wave=0
 while True:
  workers=worker_allowance('tail_wave_admission')
  if remaining()<cap+1230:break
  clock('stage4_wave_before',wave=wave,engine=engine,cap=cap,workers=workers)
  langs=['EN','FI']if workers==2 else[['EN','FI'][wave%2]]
  pp=[plant(1202600000+2*wave+i,6,f'tail_{wave}_{i}',lang)for i,lang in enumerate(langs)];specs=[dict(config=config(),ct=read(ROOT/p['packet']['path'])['ct'],engine=engine)for p in pp]
  # Tail plants are explicitly exposed synthetic controls; no gate credit.
  write(R/f'TAIL_INPUT_SEAL_{wave}1202.json',dict(packets=pp,cap_seconds=cap,gate_credit=False,Eye_authorization=False))
  oo=batch([(s,cap,f'tail_{wave}_{i}')for i,s in enumerate(specs)]);write(R/f'TAIL_OUTPUT_SEAL_{wave}1202.json',dict(outputs=oo,both_sealed_before_answers=True))
  for i,(o,p)in enumerate(zip(oo,pp)):
   g=grade(o,read(ROOT/p['answer']['path']),f'tail_{wave}_{i}');rows.append(dict(wave=wave,language=p['language'],seed=p['seed'],grade=g,**summary(o)))
  write(R/'TAIL1202.json',dict(rows=rows,engine=engine,cap_seconds=cap,gate_credit=False,Eye_calls=0));clock('stage4_wave_complete',wave=wave);checkpoint(f'stage4 synthetic M1-6 R solve-time wave{wave}');wave+=1
 write(R/'TAIL1202.json',dict(rows=rows,engine=engine,cap_seconds=cap,gate_credit=False,Eye_calls=0,stop_utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_seconds=remaining(),next_wave_fits=False));clock('stage4_complete');checkpoint('stage4 finite synthetic solve-time distribution complete')
if __name__=='__main__':main()
