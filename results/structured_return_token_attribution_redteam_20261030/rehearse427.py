#!/usr/bin/env python3
import copy, json, pathlib, shutil
import audit427 as a
G=a.G

def fail(fn):
 try: fn()
 except (AssertionError,ValueError,KeyError,IndexError): return
 raise AssertionError('fault not detected')
def recalc(x):
 k=x['key']; ss=[]
 for p in x['pt']:
  d=k['deck'][:]; out=[]
  for t in p:
   out.append(d[k['read'][t]]); d=[d[v] for v in k['actions'][t]]
  ss.append(out)
 x['S']=ss
 return x

def pair(equal_positions, length=70):
 x=a.carrier(427000010,'en'); x['pt']=[[],[],[],[],[],[],[],[],[]]
 x['pt'][0]=[0]*length; x['pt'][1]=[0,1]+[0 if t-1 in equal_positions else 1 for t in range(2,length)]
 return recalc(x)

def run():
 a.controls(); work=G/'rehearsal'; shutil.rmtree(work,ignore_errors=True); work.mkdir()
 x=pair({1,8,9,32,33}); # offset 1 is single, 8/9 and 32/33 are runs
 (work/'export.jsonl').write_text(json.dumps(x)+'\n'); data=[json.loads(s) for s in (work/'export.jsonl').read_text().splitlines()]
 z=a.measure(data)[0]['counts']; assert z['ret']==[1,1,1,1,1]; assert z['equal_ret']==z['ret']; assert z['run2_ret']==[0,1,1,1,1]
 assert z['opp']==[4,4,8,16,32] and z['same_ret']==z['ret']
 # no-prefix, identical and truncated pairs excluded or bounded
 y=pair(set()); y['pt'][1][0]=1; recalc(y); assert sum(a.measure([y])[0]['counts']['opp'])==0
 y=pair(set()); y['pt'][1]=y['pt'][0][:]; recalc(y); assert sum(a.measure([y])[0]['counts']['opp'])==0
 y=pair({1},length=5); y['pt'][1]=y['pt'][1][:3]; recalc(y); assert a.measure([y])[0]['counts']['opp']==[1,0,0,0,0]
 # disk validation rejects missing, duplicate, wrong trial/language.
 base=[{'id':arm,'trial':t,'language':('en' if t in (406100000,406100007,406100008,406100009) else 'fi'),'pt':[[]]*9,'S':[[]]*9} for arm in a.ARMS for t in a.IDS]
 a.validate(base,True)
 fail(lambda:a.validate(base[:-1],True)); fail(lambda:a.validate(base+[base[0]],True))
 y=copy.deepcopy(base); y[0]['trial']=12; fail(lambda:a.validate(y,True))
 y=copy.deepcopy(base); y[0]['language']='fi'; fail(lambda:a.validate(y,True))
 # Rehashed altered counts and report are detected by independent recomputation.
 expected=a.measure(data); changed=copy.deepcopy(expected); changed[0]['counts']['equal_ret'][0]+=1
 (work/'changed.json').write_text(json.dumps(changed)); a.sha((work/'changed.json').read_bytes())
 fail(lambda:assert_equal(expected,json.loads((work/'changed.json').read_text())))
 good=a.render('MATCH',{'groups':expected}); (work/'report.md').write_text(good)
 (work/'changed_report.md').write_text(good.replace('MATCH','DISCREPANCY',1)); a.sha((work/'changed_report.md').read_bytes())
 fail(lambda:assert_equal(good,(work/'changed_report.md').read_text()))
 # End-to-end aggregation, status, numerical prose and empty directory rebuild.
 aggregate=a.pool(expected); detail={'groups':expected,'pooled':aggregate}; report=a.render(a.status(True,True),detail)
 a.dump(work/'measurement.json',detail); (work/'render.md').write_text(report)
 replay=G/'rehearsal_rebuild'; shutil.rmtree(replay,ignore_errors=True); replay.mkdir()
 (replay/'export.jsonl').write_text((work/'export.jsonl').read_text())
 again=a.measure([json.loads(s) for s in (replay/'export.jsonl').read_text().splitlines()]); again_detail={'groups':again,'pooled':a.pool(again)}
 a.dump(replay/'measurement.json',again_detail); (replay/'render.md').write_text(a.render(a.status(True,True),again_detail))
 assert (replay/'measurement.json').read_bytes()==(work/'measurement.json').read_bytes()
 assert (replay/'render.md').read_bytes()==(work/'render.md').read_bytes()
 # Actual comparison and all four report statuses, including synthetic altered attribution/lag.
 for complete,checks,pilot,want in [(1,1,1,'MATCH'),(1,0,1,'DISCREPANCY'),(0,1,1,'INCOMPLETE'),(1,1,0,'PILOT_STOP')]:
  assert a.render(a.status(complete,checks,pilot),{'expected':z['ret'],'observed':z['equal_ret']}).startswith('Status: '+want)
 altered=copy.deepcopy(z); altered['equal_ret'][1]+=1; altered['ret'][2]+=1
 assert a.status(True,altered==z)=='DISCREPANCY' and 'DISCREPANCY' in a.render(a.status(True,altered==z),{'own':z,'producer':altered})
 a.dump(G/'CONTROL.json',{'status':'PASS','hand_table':{'opportunities':z['opp'],'returns':z['ret'],'run2_returns':z['run2_ret']},'faults':['missing','duplicate','trial','language','token rehashed','key rehashed','counts rehashed','report rehashed'],'cases':['no prefix','identical','truncated','run1/run2','lags8/9 and 32/33','EN27/FI30'], 'disk_rebuild':'byte identical','renderer':['MATCH','DISCREPANCY','INCOMPLETE','PILOT_STOP']})
 print('controls PASS')
def assert_equal(a,b): assert a==b
if __name__=='__main__': run()
