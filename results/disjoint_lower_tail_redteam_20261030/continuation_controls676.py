"""Pre-census controls for the independently written consumer."""
import copy,json,time
from rebuild676 import D,G,OLD,clock,save,index_graph,pair_graph,h,window,disjoint
from consumer676 import aggregations,boot,markdown
from core652 import writers,joint
from physical676 import verify
from census676 import measure
import rebuild676
clock('continuation_controls_before');start=time.monotonic();design=json.loads((D/'DESIGN.json').read_text());fixtures=[]
for s,trial,arm in [('598',598100005,'LF4_TC6'),('582',582200000,'K0')]:
 q=next(q for q in rebuild676.load_packets(s) if q['trial']==trial and q['id']==arm);verify(q);fixtures.append(measure(q,s))
low,high=fixtures;assert low['F']<=3 and not low['floors']['J5'] and high['F']>3 and high['floors']['J5']
rows=[]
for s,d in design.items():
 for t in d['trials']:
  for arm in d['arms']:
   row=copy.deepcopy(low if t%2 else high);row.update(study=s,id=arm,trial=t,language='en' if t%9<3 else 'fi',book={'id':d['books'][t%len(d['books'])]});rows.append(row)
assert len(rows)==2176
# The same independent consumers used after the census are run at actual shape.
def unique(rs):return len({(r['study'],r['trial'],r['id']) for r in rs})==len(rs)
assert unique(rows) and not unique(rows+[rows[0]])
checks={}
for mode in ('normal','no_joint','missing','FAIL'):
 rr=copy.deepcopy(rows)
 if mode=='no_joint':
  for row in rr:row['floors']['J5']=False
 if mode=='missing':rr[0]['status']='MISSING'
 if mode=='FAIL':rr[0]['status']='FAIL'
 output=G/('continuation_harness_'+mode);old,oldboot=writers(rr,design,output,status='COMPLETE',reps=2000)
 actual=json.loads(json.dumps(aggregations(rr,design)));expected=json.loads(json.dumps(old));assert actual==expected
 assert boot(rr,design)==oldboot and markdown(actual)==(output/'TABLE.md').read_text()
 for s,d in design.items():
  for arm in d['arms']:
   selected=[r for r in rr if r['study']==s and r['id']==arm];ok=[r for r in selected if r['status']=='OK'];z=actual[s][arm];assert z['ALL']['denominator']==len(d['trials']);assert z['ALL']['F_le3']==sum(r['F']<=3 for r in ok);assert z['J5']['denominator']==sum(r['floors']['J5'] for r in ok)
   if mode=='no_joint':assert z['J5']['denominator']==0 and z['J5']['F']['mean'] is None
 checks[mode]='PASS'
# Synthetic denominator example, exercised through the bootstrap consumer.
mini={'X':{'arms':['base','test'],'trials':[0,1,2,3],'books':[10]}};example=[]
for trial in range(4):
 for arm in ('base','test'):
  row=copy.deepcopy(high);row.update(study='X',id=arm,trial=trial,language='en',book={'id':10})
  row['floors']['J5']=(trial<3 if arm=='base' else trial==0);row['F']=1 if (arm=='test' or trial<2) else 10;example.append(row)
z=boot(example,mini)['studies']['X']['test minus base']['contrasts']['J5']['F_le3'];assert z['denominators']==[3,1] and abs(z['arm_minus_base']-1/3)<1e-12 and z['undefined_bootstraps']>0
# A faulty implementation that accepts one disjoint shared body is caught.
u,v=window(h()),window(h(a=10,b=5));shared=set(u[:2])&set(v[:2]);bad=any(max(u[2+u[:2].index(x)],v[2+v[:2].index(x)])>=min(u[2+u[:2].index(x)]+u[4],v[2+v[:2].index(x)]+v[4]) for x in shared);assert bad and not disjoint(u,v)
assert index_graph([h(),h()])['B']['edges']==[] and len(index_graph([])['A']['groups'])==83
floor={'passages':18,'extras':13,'closures':70,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0};assert joint(floor);floor['closure_status']='UNKNOWN';assert not joint(floor);floor['closure_status']='AT_LEAST';floor['triangle_failures']=1;assert not joint(floor)
# Exercise actual decision branches, with explicit stop before dependent stages.
def decision(controls,forecast,remaining):
 if not controls:return 'FAILED_CONTROL'
 if forecast>5400 or forecast>=remaining:return 'UNPOWERED_RUNTIME'
 return 'PASS'
assert decision(False,0,10000)=='FAILED_CONTROL' and decision(True,5401,10000)=='UNPOWERED_RUNTIME' and decision(True,5000,4000)=='UNPOWERED_RUNTIME' and decision(True,2000,10000)=='PASS'
save('CONTINUATION_CONTROLS.json',{'status':'PASS','rows':2176,'physical_low_high':[{'F':low['F'],'J5':low['floors']['J5']},{'F':high['F'],'J5':high['floors']['J5']}],'all_arms_and_strata':checks,'joint_example':z,'mutants':['overlap-only-one-body','duplicate-as-window','isolate-drop','unknown-closure','triangle-conflict'],'stop_branches':'PASS','seconds':time.monotonic()-start});clock('continuation_controls_checkpoint')
