import sys
print('ENTRY815',flush=True)
import os,signal,faulthandler
faulthandler.enable();signal.alarm(0)
from pathlib import Path
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONPYCACHEPREFIX=str(D/'generated/cache'))
sys.path.insert(0,str(D))
import json,time,hashlib
from science import canon,tables,primary,write_run,summary,execute
from oracle import reconstruct
from validate import controls,check_directory,pilot_faults
stage=sys.argv[1]
def save(name,x):(D/name).write_text(canon(x))
if stage=='interrupt':
    print('INTERRUPT_READY815',flush=True)
    signal.pause()
elif stage=='prepare':
    # Construction only: no residual algorithm or numerical result is evaluated here.
    save('TABLES.json',tables())
elif stage=='controls':
    expected=reconstruct();o=primary();assert o==expected
    path=D/'generated/control';write_run(path,o);check_directory(path,expected)
    result=controls(expected);save('CONTROLS.json',result)
elif stage in ('pilot_a','main_a'):
    path=D/'generated'/stage;o=primary();write_run(path,o)
elif stage in ('pilot_b','main_b'):
    # No primary-file read until independently rebuilt objects AND reports are sealed.
    path=D/'generated'/stage;o=reconstruct();seal=write_run(path,o)
    save(stage.upper()+'_PRECOMPARE_SEAL.json',seal)
elif stage in ('pilot_compare','main_compare'):
    prefix=stage.split('_')[0];a=D/'generated'/(prefix+'_a');b=D/'generated'/(prefix+'_b')
    expected=json.loads((b/'OBJECT.json').read_text());d=check_directory(a,expected);check_directory(b,expected)
    files={}
    for name in ['OBJECT.json','DECISION.json','REPORT.md']:
        aa=(a/name).read_bytes();bb=(b/name).read_bytes();assert aa==bb
        files[name]=dict(bytes=len(aa),sha256=hashlib.sha256(aa).hexdigest())
    result=dict(status='PASS',summary=d,files=files)
    if prefix=='pilot':result['planted_faults']=pilot_faults(expected)
    save(prefix.upper()+'.json',result)
elif stage=='witnesses':
    # Opens ONLY owned, already compared main objects.
    o=json.loads((D/'generated/main_b/OBJECT.json').read_text());by={c['table']['id']:c for c in o['cases']};out={}
    for law,histories,probe,merger in [('RL22',['00','10'],'0','1'),('P',['00','02'],'00',None),('ER',['00','02'],'00',None)]:
        c=by[law];m=c['table'];states=[execute(m,0,h)[1] for h in histories]
        full=c['panels']['universal_full'];r=next(r for r in full['rows'] if r[:2]==states)
        out[law]=dict(histories=histories,states=states,physical=[m['states'][s] for s in states],probe=probe,
                      outputs=[execute(m,s,probe)[0] for s in states],row=r,
                      reachable=c['reachable'],classes=full['classes'],reachable_classes=c['panels']['universal_reachable']['classes'])
        if merger:out[law]['merge_outputs']=[execute(m,s,merger) for s in states]
        if law in ('P','ER'):out[law]['restricted_row']=next(r for r in c['panels']['alt_full']['rows'] if r[:2]==states)
    save('WITNESSES.json',out)
else:raise ValueError(stage)
print('DONE815 '+stage,flush=True)
