"""Unexecuted archival regeneration driver for the UNCHANGED frozen kernels.

Does not overwrite original evidence or confer a fresh gate/cadence claim.
Historical wall-clock controller is retained unchanged in run.py. This driver
allows exact scientific JSON regeneration after that historical deadline.
"""
import os,sys,signal,faulthandler,json,hashlib
from pathlib import Path
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[key]='1'
signal.alarm(0)
for timer in [signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF]:
    signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY862_ARCHIVAL_REPRODUCTION',flush=True)
from schema import FULL,SMALL,STREAMS,recipe_copy
from route import catalogue,persist_route,encode,parse_entire

root=Path(__file__).resolve().parent
stage=sys.argv[1]
target=root/'generated'/'reproduced'/stage
target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():
    raise RuntimeError('ABSENT_STORAGE_REQUIRED; retain earlier evidence')
if stage in ['coldA','coldB','mainA','mainB','mutant1','mutant2']:
    # Nothing from A is read before B's complete output and C are constructed.
    report=catalogue('B' if stage.endswith('B') else 'A',FULL,
                     mutant={'mutant1':'M1','mutant2':'M2'}.get(stage))
    c=persist_route(target,report,FULL)
    actual=[]
    for stream in STREAMS:
        raw=(target/(stream+'.json')).read_bytes()
        actual.append({'stream':stream,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    # This is after sealing the regenerated complete streams, never a B input.
    expected=json.loads((root/(stage.upper()+'.json')).read_text())['seals']
    if actual!=expected:
        raise RuntimeError('ARCHIVAL_BYTES_DIFFER')
    print(json.dumps({'stage':stage,'all_ten_streams_byte_exact':True,'summary':c['summary']},sort_keys=True))
elif stage=='controls':
    target.mkdir()
    specifications=[('baseline',{},None),('epsilon',{'words':[[]]},None),
        ('null_size',{'tiny':[]},None),('empty_N1',{'tiny':[[1,1]]},None),
        ('singleton_N2',{'tiny':[[2,1]]},None),('empty_AeqN',{'tiny':[[3,3]]},None),
        ('boundary_A1',{'tiny':[[3,1]]},None),('cap0',{},'cap0')]
    for name,changes,special in specifications:
        recipe=recipe_copy(SMALL)
        recipe.update(changes)
        persist_route(target/name,catalogue('A',recipe,cap=0 if special=='cap0' else None),recipe)
    faults=['illegal_edge','delete_vertex','component','endpoint','path_witness',
        'inverse','omit_row','duplicate_row','empty_row','observer','verdict',
        'summary','reset_record','copy','naming']
    for name in faults+['physical_reset','physical_action','physical_order','false_completion']:
        if name=='false_completion':
            report=catalogue('A',SMALL,cap=0)
            report['complete']=True
        else:
            mutant={'physical_reset':'RESET','physical_action':'M1','physical_order':'M2'}.get(name)
            report=catalogue('A',SMALL,mutant=mutant,fault=None if mutant else name)
        persist_route(target/name,report,SMALL)
    original=encode(catalogue('A',SMALL))
    for name,raw in [('malformed',original[:-2]),('trailing',original+b'{}'),
                     ('duplicate_key',b'{"complete":true,"complete":false}')]:
        try:
            parse_entire(raw)
        except (ValueError,UnicodeError) as exc:
            (target/(name+'.failure')).write_text(repr(exc)+'\n')
        else:
            raise RuntimeError('ARCHIVAL_PARSER_CONTROL_FAILED')
    print('Archived control streams regenerated; no new prospective claim.')
else:
    raise RuntimeError('UNKNOWN_ARCHIVAL_STAGE')
