"""Only selected pre-seal definitions execute; no historical import."""
import faulthandler, signal, json, time
faulthandler.enable()
signal.alarm(0)
print('ENTRY probe809',flush=True)
from read809 import D, POST, authenticate, event
rel=json.loads((D/'PIN_METADATA_RELOCATION.json').read_text())
pins={r['destination']:r['copy_sha256'] for r in rel}
authentication=[authenticate(k,pins[k]) for k in POST]
ns={}
exec(compile((D/'generated/pre_selected.py').read_text(),'<owned-pre-selected>','exec'),ns)
attempt=[]
for n,a in ((6,3),(11,3),(11,4),(18,4)):
    try:
        ns['params'](n,a)
    except NameError as e:
        assert e.name=='ORIGINAL_FORKS'
        attempt.append({'n':n,'a':a,'exception':'NameError','name':e.name})
    else:
        raise AssertionError('unexpected dependency resolution')
x={'label':'INPUT_LIMITED','authentication':authentication,'params_attempts':attempt,
   'required_dependency':'source_model795.py:ORIGINAL_FORKS',
   'reason':'Historical assignment is not ast.literal_eval-compatible; literal-only boundary excludes it',
   'post_scientific_reads':0,'historical_imports':0,'fixtures':0,
   'numerical_production':False,'boundary_widened':False}
(D/'INPUT_LIMITED.json').write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
event(kind='checkpoint',stage='dependency_probe',label='INPUT_LIMITED',post_authorized=False)
print(json.dumps(x,sort_keys=True))
