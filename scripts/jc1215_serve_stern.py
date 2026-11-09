"""Read-only wait for the external worker, then the prepared parent root stage."""
from jc1215_common import *
def main():
    clock('await_frozen_STERN_Eye_verdict');last=0;status='NOT_RUN_TIME'
    while (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>RESERVE+30:
        watch();publication();j=job_path();s=read(j/'PROGRESS.json')
        if 'eye_M1_STERN17' in s['completed']:status='READY';break
        runner=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
        if runner in ['failed','stopped','complete'] and s.get('phase') in ['publication_required','failed']:
            status='ADOPTION_REQUIRED';break
        if time.monotonic()-last>=60:
            print(json.dumps(dict(utc=utc(),phase=s['phase'],completed=len(s['completed']),Eye_imports=s['Eye_imports'],foreground_numerical_workers=0)),flush=True);last=time.monotonic()
        time.sleep(30)
    watch(True);dump('WAIT_STERN1215',dict(utc=utc(),status=status,external_phase=s['phase'],remaining_seconds=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds(),reason='Frozen external Eye call has not sealed its verdict before closeout' if status=='NOT_RUN_TIME' else status,Eye_bytes_opened=0))
    if status=='READY':
        from jc1215_stern_compare import main as compare
        from jc1215_stern_roots import main as roots
        compare();roots();compare()
    else:checkpoint('read-only STERN17 wait checkpoint '+status)
if __name__=='__main__':main()
