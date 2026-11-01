print('ENTRY802 delivery-check',flush=True)
import faulthandler
faulthandler.enable()
import json,os,runpy,signal,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
print('READY802 delivery-check',flush=True)
# Supply per-command Git settings to every metadata child of the artifact checker.
settings=(('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0'))
os.environ['GIT_CONFIG_COUNT']=str(len(settings))
for i,(key,value) in enumerate(settings):os.environ[f'GIT_CONFIG_KEY_{i}']=key;os.environ[f'GIT_CONFIG_VALUE_{i}']=value
if sys.argv[1]=='node':
    for timer in (signal.ITIMER_PROF,signal.ITIMER_REAL,signal.ITIMER_VIRTUAL):signal.setitimer(timer,0)
    os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(ROOT/'tests/test_research_map.cjs')])
else:
    original=subprocess.Popen;handles=[]
    class Tracked(original):
        def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);handles.append(self)
    subprocess.Popen=Tracked
    script={'artifact':'check_artifact_budget.py','map':'build_research_map.py'}[sys.argv[1]]
    sys.argv=[str(ROOT/'scripts'/script)]
    try:runpy.run_path(sys.argv[0],run_name='__main__')
    finally:
        for p in handles:
            if p.returncode is None:p.wait()
        assert all(p.returncode is not None for p in handles)
        (D/'generated'/('delivery-'+script+'.json')).write_text(json.dumps(dict(children=[dict(pid=p.pid,returncode=p.returncode,collected=p.returncode is not None) for p in handles],all_collected=True),indent=2)+'\n')
