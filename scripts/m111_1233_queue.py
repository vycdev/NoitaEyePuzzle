"""Bounded sequential task-local stage controller; never inspects processes."""
from m111_1233_common import *

def main():
    setup();clock('followup_queue_start');rows=[]
    while not(R/'LATE_MAIN1233.json').exists():
        if(END-dt.datetime.now(dt.timezone.utc)).total_seconds()<1200:
            dump('FOLLOWUP_QUEUE1233',dict(utc=utc(),rows=rows,reason='Primary stage still running with insufficient remaining budget.'));return
        time.sleep(15)
    jobs=[('language_prepare','m111_1233_language.py','prepare',150),('language_power','m111_1233_language.py','main',1100),('prefix_component','m111_1233_oracle.py','main',650),('rare_fiber','m111_1233_fiber.py','main',120),('seed_replay','m111_1233_replay.py','main',600)]
    for label,script,entry,envelope in jobs:
        clock('followup_'+label);remaining=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if remaining<envelope+300:
            rows.append(dict(stage=label,status='UNRUN_TIME_LIMIT',remaining_seconds=remaining,required_envelope_plus_closeout=envelope+300));continue
        start=utc();p=subprocess.run([PY,'-B',str(ROOT/'scripts'/script),entry],cwd=ROOT,env=os.environ.copy());rows.append(dict(stage=label,status='COMPLETE'if p.returncode==0 else'ERROR',returncode=p.returncode,start=start,end=utc()));dump('FOLLOWUP_QUEUE1233',dict(utc=utc(),rows=rows));print('FOLLOWUP',label,p.returncode,flush=True)
        if p.returncode!=0:break
    checkpoint('stage5 sequential followup queue receipts')

if __name__=='__main__':main()
