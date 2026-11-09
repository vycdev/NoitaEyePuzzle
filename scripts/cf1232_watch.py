"""Bounded read-only wait for the already-running puzzle job; no submission."""
from cf1232_common import *
from cf1232_job import JOB,OUT,collect,snapshot
def main():
    setup();clock('stage4_readonly_watch_start');cutoff=DEADLINE-dt.timedelta(minutes=40)
    lastcheck=0;laststatus='';ticks=0
    try:
        while dt.datetime.now(dt.timezone.utc)<cutoff:
            now=time.monotonic()
            if now-lastcheck>=300:
                laststatus=job_status('stage4_watch');lastcheck=now;clock('stage4_watch');disk('watch',False)
                if ' running,' not in laststatus:
                    f=read(R/'JOBCOLLECT_FREEZE1232.json');assert pin(ROOT/'scripts/cf1232_job.py')==f['collector']
                    collect();print('JOB_COLLECTED',flush=True);return
            p=read(OUT/'PROGRESS.json')
            state=dict(utc=utc(),cutoff=cutoff.isoformat(),completed=p.get('completed'),planned=p.get('planned'),current=p.get('current'),statuses=p.get('statuses'),complete_equal_prefix=p.get('complete_equal_prefix'),workers_this_task=0,runner=laststatus)
            write(G/'outputs/WATCH1232.json',state)
            print(json.dumps(state),flush=True);ticks+=1
            time.sleep(min(60,max(.01,(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds())))
        if ' running,' not in job_status('stage4_cutoff'):
            f=read(R/'JOBCOLLECT_FREEZE1232.json');assert pin(ROOT/'scripts/cf1232_job.py')==f['collector'];collect()
        else:
            snapshot('The runner still reports running at the explicit40minutes-before-deadline cutoff; no final job result can yet be collected.')
            checkpoint('stage4 job still running at collection cutoff; progress only')
    except BaseException as e:
        dump('WATCH_STOP1232',dict(utc=utc(),error=repr(e),job_intervention=False,ticks=ticks));raise
if __name__=='__main__':main()
