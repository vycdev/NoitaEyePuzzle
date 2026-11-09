"""Bounded final research stages, sequential after the existing worker queue."""
from m111_1233_common import *

def main():
    setup();clock('tail_queue_freeze');dump('TAIL_QUEUE_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),order='Wait for the existing followup queue to finish. Then canonical admission, only if admitted its frozen roots and only if roots survive its pilot/gate route; canonical seed replay; optional paired language-prefix comparison. No parallel numerical stage. Keep300seconds for closeout.'));checkpoint('stage5 freeze bounded final research queue')
    while True:
        p=R/'FOLLOWUP_QUEUE1233.json'
        if p.exists():
            q=read(p);rows=q.get('rows',[])
            if rows and(rows[-1]['stage']=='seed_replay'or any(r['status']=='ERROR'for r in rows)):break
        if(END-dt.datetime.now(dt.timezone.utc)).total_seconds()<600:return
        time.sleep(15)
    if any(r['status']=='ERROR'for r in rows):print('TAIL_WAITING_ON_OWN_STAGE_ERROR',rows[-1],flush=True);return
    done=[]
    def run(script,entry,envelope):
        clock('tail_'+script+'_'+entry);remaining=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if remaining<envelope+300:done.append(dict(script=script,entry=entry,status='UNRUN_TIME_LIMIT',remaining_seconds=remaining));return False
        start=utc();p=subprocess.run([PY,'-B',str(ROOT/'scripts'/script),entry],cwd=ROOT,env=os.environ.copy());done.append(dict(script=script,entry=entry,status='COMPLETE'if p.returncode==0 else'ERROR',code=p.returncode,start=start,end=utc()));dump('TAIL_QUEUE1233',dict(utc=utc(),rows=done));print('TAIL',script,entry,p.returncode,flush=True);assert p.returncode==0;return True
    if run('m111_1233_canonical.py','admission',180):
        if read(R/'CANONICAL_ADMISSION1233.json')['admitted']:
            if run('m111_1233_canonical.py','roots',120):
                survivor = read(R/'CANONICAL_ROOTS1233.json')['label'] == 'EYE_SURVIVES'
                run('m111_1233_canonical_run.py', 'main', 1100 if survivor else 30)
        run('m111_1233_canonical_replay.py','main',120)
    if(END-dt.datetime.now(dt.timezone.utc)).total_seconds()>=950:
        if run('m111_1233_language_oracle.py','freeze',120):run('m111_1233_language_oracle.py','main',650)
    else:done.append(dict(stage='optional_paired_language_prefix',status='UNRUN_TIME_LIMIT',reason='Frozen case envelopes plus300secondcloseout do not fit.'))
    dump('TAIL_QUEUE1233',dict(utc=utc(),rows=done));checkpoint('stage5 final research queue complete')

if __name__=='__main__':main()
