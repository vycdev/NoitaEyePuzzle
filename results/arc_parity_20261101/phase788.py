print('788_PHASE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
def run():
 checkpoint('stage3_reduce_before');rs=readrows('pilot');validate(rs,expected('pilot'),'pilot',read(D/'PLAN_EXPECTATIONS.json'));inst={}
 for name,a,b,e in [('K0_RUN5','K0_W1','R63_W2','RUN5'),('R63_bin1','R63_W2','K0_W1','bin1')]:
  rr=rs if e!='bin1'else[dict(r,bin1=r['gates']['bin1'])for r in rs];inst[name]=paired(rr,a,b,e)
 inst['passed']=all(inst[k]['p']<.01 for k in ['K0_RUN5','R63_bin1']);write(D/'INSTRUMENT.json',inst);s=state();s.update(instrument=inst['passed'],cohort_started=True);seal(s)
 if not inst['passed']:
  write(D/'MAIN_NOT_RUN.json',dict(reason='INSTRUMENT_WEAK',gate=inst));checkpoint('stage3_complete',instrument=False);return
 import power788;power788.run()
 tim=[read(D/f'PILOT_COUNTS_PART{i}.json')for i in [0,1]];speed=len(rs)/max(x['seconds']for x in tim);remaining=12900-elapsed()-1200;n=4096;nn=1024;built=read(D/'BUILD_STATUS.json')['built'];report_counts={a:1024 if built[a]else 0 for a in REPORT};shrinks=[]
 def blocks():return sum(built[a]for a in PRIMARY)*n+sum(built[a]for a in NULL_PARENTS)*nn+sum(report_counts.values())
 for a in reversed(REPORT):
  if blocks()/speed<=remaining:break
  if report_counts[a]:report_counts[a]=0;shrinks.append(a+' NOT_RUN by frozen shrink order')
 if blocks()/speed>remaining:n=3072;nn=768;shrinks.append('all built primaries3072 and nulls768')
 write(D/'MAIN_ALLOCATION.json',dict(n=n,nulln=nn,report_counts=report_counts,shrinks=shrinks,blocks=blocks(),pilot_blocks=len(rs),two_worker_blocks_per_s=speed,forecast_seconds=blocks()/speed,remaining_before_validation_delivery=remaining,unspent_stage_minutes_transferred=True,not_built=[a for a in PRIMARY+REPORT if not built[a]]))
 checkpoint('stage3_complete',instrument=True,allocation=read(D/'MAIN_ALLOCATION.json'))
 for slot in [0,1]:queue('021_main',slot,'cohort788.py',[slot,'main',n])
if __name__=='__main__':run()
