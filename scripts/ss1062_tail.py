"""Dependent stages only;run after the sealed P1 pilot has exited."""
from ss1062_common import *
def run(script,*args):
    clock('controller_before_stage',script=script,args=args)
    subprocess.run([PY,str(ROOT/'scripts'/script),*args],check=True)
def main():
    assert (R/'P1_PILOT1062.json').exists()
    run('ss1062_next.py','gatefreeze')
    if (R/'P1_GATE_FREEZE1062.json').exists():
        run('ss1062_pcampaign.py','gate');run('ss1062_next.py','aftergate')
    write(R/'P1_CONCLUSION1062.json',dict(pilot=pin(R/'P1_PILOT1062.json'),stage4=pin(R/'P1_STAGE4_STATUS1062.json'),no_tuning=True))
    # Tail is expressly authorized even if the marks pilot/gate fails.
    for action in ['controls','pilotfreeze','pilot','gatefreeze','gate','eyefreeze','eye']:
        try:run('ss1062_fold.py',action)
        except Exception as e:
            write(R/'FOLD_STOP1062.json',dict(status='FAILED_STAGE',stage=action,error=str(e),utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_tail_not_run=True))
            raise
        if action=='controls' and read(R/'FOLD_CONTROLS1062.json')['status']!='PASS':break
        if action=='pilot' and read(R/'FOLD_PILOT1062.json')['status']!='PILOT_PASS':break
        if action=='gate' and read(R/'FOLD_GATE1062.json')['status']!='GATE_PASS':break
    clock('scientific_stages_complete')
if __name__=='__main__':main()
