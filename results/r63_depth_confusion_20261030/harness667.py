import json,pathlib,time
from confusion667 import *
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
def gate(rows,status='PASS',budget=1):
 if status=='FAILED_CONTROL':return 'FAILED_CONTROL'
 if budget<=0:return 'EXHAUSTED_BUDGET'
 if not rows:return 'EMPTY'
 counts=collections.Counter(r['id'] for r in rows)
 if [counts[a] for a in ARMS]!=F['allocations']:return 'MISSING_ROWS'
 if not populations(rows):return 'NO_CORNERS'
 return 'PASS'
def run():
 t=time.monotonic(); cc={'R_6_3':(365,393),'R_6_3_NULL':(16,20),'K0':(63,65),'LF4_TC6':(34,30),'QT_TC6_3':(38,36),'R_4_3':(88,91),'R_8_0':(30,26)};rows=[]
 for arm,n in zip(ARMS,F['allocations']):
  for i in range(n):
   lang='en' if i%2==0 else 'fi';j=i//2;r={'id':arm,'trial':i,'language':lang,'book':{'id':j%9},'group_corner':j<cc[arm][lang=='fi']};r.update({f:0 for f in FEATURES});rows.append(r)
 write(G/'fixture_population.json',rows);rows=json.loads((G/'fixture_population.json').read_text());assert gate(rows)=='PASS';assert gate([])=='EMPTY' and gate(rows[:-1])=='MISSING_ROWS' and gate([{**r,'group_corner':False} for r in rows])=='NO_CORNERS' and gate(rows,'FAILED_CONTROL')=='FAILED_CONTROL' and gate(rows,budget=0)=='EXHAUSTED_BUDGET'
 try:populations(rows+[rows[0]]);raise AssertionError('duplicate accepted')
 except AssertionError as e:assert str(e)!='duplicate accepted'
 bad=rows[0].copy();del bad[FEATURES[0]]
 try:populations([bad]);raise AssertionError('missing field accepted')
 except KeyError:pass
 t1=time.monotonic();base=score(rows);assert all(v['p']==.5 and v['outside']==0 for r in base for v in r['values'].values());print('identical score',time.monotonic()-t1,flush=True)
 for r in rows:
  if r['id']=='K0':r.update({f:1 for f in FEATURES})
 write(G/'fixture_shift.json',rows);shift=score(json.loads((G/'fixture_shift.json').read_text()))
 selected=[r['values']['R_6_3'] for r in shift if r['arm']=='K0'];assert selected and all(v['p']==0 and v['outside']==16 for v in selected)
 # Independent analytical count: all reference leave-one-out values are zero, target has 16 outside.
 assert all(v['calibration'][0]==v['n'] and v['equal']==0 for v in selected)
 write(D/'SERIALIZED_CONTROLS.json',{'status':'PASS','actual_allocations':F['allocations'],'corner_counts':cc,'same_writer':True,'identical_records':len(base),'shift_records':len(selected),'shift_p':0,'shift_outside':16,'branches':['empty','missing row','missing field','duplicate','nonempty no corners','FAILED_CONTROL','exhausted budget'],'repair':'Initial rehearsal conflated empty with no-corners and did not test a missing allocated row; added distinct cases and reran once.','seconds':time.monotonic()-t,'note':'constant populations analytical calibration is all zero; finite-band shift has upper mid-tail exactly zero'})
 print('PASS',time.monotonic()-t,flush=True)
if __name__=='__main__':run()
