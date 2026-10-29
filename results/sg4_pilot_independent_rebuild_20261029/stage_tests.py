import copy,json
from historical_shape import stage
from aggregate import SC,TH,MR
r=json.loads(next(open('generated/pilot8_v2.jsonl')));base=[]
for t in range(48):
 for arm in ('SG4','TB3'):
  q=copy.deepcopy(r);q.update(id=arm,trial=262000000+t,language='en' if t%2==0 else 'fi',S2=66,E8=.2 if arm=='SG4' else .4,C6=40,doubles=0,triangle_failures=0,closure_status='EXACT',counts=[4,11,17,34,0]);q.update(SC);q.update(MR);q.update(TH);q['dropped']=copy.deepcopy(r['dropped']);base.append(q)
z=stage(base);assert z['pass_binding'],z['binding']
criteria=list(z['binding']['criteria']); failures={}
for name in criteria:
 rows=copy.deepcopy(base)
 for q in rows:
  if q['id']!='SG4':continue
  if name.startswith('floor '):q[name[6:]]=TH[name[6:]]-1
  elif name=='zero adjacent doubles':q['doubles']=1
  elif name=='S2 interval contains66':q['S2']=1
  elif name=='median b>=110.904':q['b']=1
  elif name=='mean E8 decrease>0':q['E8']=.3 if q['trial']%48<40 else 100
  elif name=='sign p<.01':q['E8']=.1 if q['trial']%2==0 else .5
 v=stage(rows);failed=v['binding']['reasons'];assert name in failed and not v['pass_binding'],(name,failed);failures[name]=failed
print(json.dumps({'status':'PASS','actual_finalizer_single_criterion_failures':failures},indent=2))
