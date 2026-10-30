import runpy,json,time,pathlib,sys
D=pathlib.Path(__file__).parent;sys.path.insert(0,str(D))
from rebuild719 import independent_bootstrap,independent_metrics,normalize
from consume719 import metrics
x=runpy.run_path(str(D/'controls719.py'));p,q=x['p'],x['q'];a=json.loads((D/'CONTROL_BOOTSTRAP.json').read_text())['intervals']
assert normalize(independent_metrics(list(p.values())))==normalize(metrics(list(p.values())))
t=time.monotonic();b=independent_bootstrap(p,q)
assert normalize(a)==normalize(b),'independent 2000-draw intervals differ'
(D/'CONTROL_REBUILD.json').write_text(json.dumps({'status':'PASS','repetitions':2000,'canonical_precision_decimal_places':12,'bootstrap_interval_fields':len(b),'seconds':time.monotonic()-t},indent=2)+'\n')
print('independent bootstrap rebuilt',time.monotonic()-t)
