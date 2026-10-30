import sys,runpy,time,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
x=runpy.run_path(str(pathlib.Path(__file__).with_name('controls719.py')))
t=time.monotonic();v=x['bootstrap'](x['p'],x['q'],reps=2000)
assert all(a['interval']==[0,0] or a['undefined']==2000 for k,a in v.items() if k.startswith('paired_'))
out={'status':'PASS','repetitions':2000,'allocation':[16384,4096],'seconds':time.monotonic()-t,'intervals':v}
pathlib.Path(__file__).with_name('CONTROL_BOOTSTRAP.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('full-size bootstrap control PASS',out['seconds'])
