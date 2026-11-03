"""Budget admission for the separately frozen persona supplement."""
from m65_common import *
import m65_supplement as s

def run_supplement():
 assert any(json.loads(x)['stage']=='marathon65_complete'for x in(R/'CLOCK.jsonl').read_text().splitlines())
 assert not(R/'SUPPLEMENT_COMPLETE.json').exists();t=time.monotonic();before=used();stages=read(R/'STAGES.json');marks={}
 write(R/'SUPPLEMENT_ADMIN_ADDENDUM.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_own_data=True,files={str(Path(__file__).relative_to(ROOT)):sha(__file__)},scope='Outer rolling cost/stage admission only; frozen MVX model,solver,seeds,nulls and success rule unchanged. One numerical worker because shared slot is busy.'))
 try:
  st=time.monotonic();s.stage2();marks['stage2_seconds']=time.monotonic()-st;assert marks['stage2_seconds']+stages['stage2']['seconds']<2100
  st=time.monotonic();power=s.phase('PILOT');marks['pilot_seconds']=time.monotonic()-st
  if not power:write(R/'SUPPLEMENT_COMPLETE.json',dict(label='PILOT_FAILS',stage_seconds=marks,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));return
  cost=read(G/'outputs/SUPP_COST.json');per=max(1,cost['seconds']+cost['independent_recount']['seconds']);forecast=16*per+120;admit=used()+forecast+1200<14400 and stages['stage3']['seconds']+marks['pilot_seconds']+forecast<3600;write(R/'SUPPLEMENT_ADMISSION.json',dict(label='ADMITTED'if admit else'INCOMPLETE',cost_seconds=per,gate_forecast_seconds=forecast,used_seconds=used(),close_reserve_seconds=1200,stage3_remaining_seconds=3600-stages['stage3']['seconds']-marks['pilot_seconds'],same_frozen_settings=True));assert admit,'SUPPLEMENT_TIME_LIMIT'
  st=time.monotonic();passed=s.phase('GATE');marks['gate_seconds']=time.monotonic()-st
  if passed:
   forecast=42*per+120;assert used()+forecast+1200<14400 and stages['stage4']['seconds']+forecast<2100,'SUPPLEMENT_EYE_TIME_LIMIT';st=time.monotonic();s.eye();marks['stage4_seconds']=time.monotonic()-st
  write(R/'SUPPLEMENT_COMPLETE.json',dict(label=read(R/'SUPPLEMENT_EYE_RESULT.json')['label']if(R/'SUPPLEMENT_EYE_RESULT.json').exists()else'GATE_FAILS',stage_seconds=marks,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 finally:charge('supplement_outer_overhead',max(0,time.monotonic()-t-(used()-before)))
if __name__=='__main__':globals()[sys.argv[1]]()
