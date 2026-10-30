import audit as a, pathlib, json, hashlib, time, datetime, shutil
p=a.P; g=p/'generated'/'supplementary_v2';g.mkdir(exist_ok=False)
def seal(name,obj):
 f=g/(name+'.json');a.write(f,obj);return {'file':str(f.relative_to(p)),'bytes':f.stat().st_size,'sha256':a.sha(f.read_bytes())}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
freeze=json.loads((p/'SUPPLEMENT_FREEZE_V2.json').read_text())
for x in freeze['pins']:
 b=(p/x['path']).read_bytes();assert len(b)==x['bytes'] and a.sha(b)==x['sha256']
start=time.monotonic(); arr, inv=a.read_inputs(); t=time.monotonic(); rows,d=a.analyze(arr,range(2)); pilot=seal('pilot',{'rows':rows,'differences':d,'inventory':inv});pilot_s=time.monotonic()-t
remaining=10800-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T02:44:54+00:00')).total_seconds()
forecast=2*(pilot_s/2*6+pilot_s/2*8+pilot_s)+900
assert forecast<remaining
forecast_receipt=seal('forecast',{'pilot_seconds':pilot_s,'remaining_seconds':remaining,'forecast_seconds':forecast,'pass':True,'utc':now()})
t=time.monotonic();first=a.export(g/'all',arr,inv); all_s=time.monotonic()-t;full=seal('all_seal',{'result':{'bytes':(g/'all/result.json').stat().st_size,'sha256':a.sha((g/'all/result.json').read_bytes())},'utc':now()})
t=time.monotonic();re=a.export(g/'rebuild',*a.read_inputs()); rebuild_s=time.monotonic()-t; assert first==re
# Previous comparison receipts were exposed before this supplementary freeze; do not imply blind comparison.
prior=json.loads((p/'generated/first/result.json').read_text()); assert first==prior
result={'status':'MATCH','pilot_seal':pilot,'forecast':forecast_receipt,'all_seal':full,'all_seconds':all_s,'rebuild_seconds':rebuild_s,'rebuild_equal':True,'prior_independent_result_equal':True,'comparison_report':first['prose'],'utc':now(),'blindness':'step430 receipts were already opened before supplementary freeze; replay is not blind'}
a.write(p/'SUPPLEMENT_REPLAY_V2.json',result);print(json.dumps(result,indent=2))
