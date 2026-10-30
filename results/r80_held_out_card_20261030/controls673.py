import json,math,pathlib,time
from counters673 import h_route,predicates,FLOORS
from recount673 import recount
from physical673 import verify
from slow673 import slow_detect,slow_floors
from depth673 import H,calibrate
from reconstruct673 import rebuild,render,placement2
from report673 import write,placement
from runner673 import run,DEADLINE,clock
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';clock('final_controls_before');t=time.monotonic()
def eq(a,b):
 if isinstance(a,(float,int)) and isinstance(b,(float,int)):return math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-9)
 return a==b
# Tiny exact nine-body-compatible H fixture, with opening overridable only in the test.
s=[[0,1],[0,2]];a=h_route(s,[],opening=(1,1));b=recount(s,[],opening=(1,1));expected={'flatness':120.5,'b':81.,'bc':81.,'T_b':None,'T_bc':None,'EW_raw':79/162,'EW_b':-1/82,'EW_bc':-1/82,'C6':-1.,'F_early':None,'F_late':None,'slope':None,'E8':None,'P8':None,'first_event_H':None,'rise':None}
for f,v in expected.items():assert eq(a[f],v) and eq(b[f],v),(f,a[f],b[f],v)
x=[0]+[1+(i%30) for i in range(67)];y=[0]+[40+(i%30) for i in range(67)]
for lag in (1,2,5,17):y[1+lag]=x[1+lag]
a=h_route([x,y],[],opening=(0,0));b=recount([x,y],[],opening=(0,0))
for k in b:assert eq(a[k],b[k]),k
assert [a['lag_counts'][i] for i in (0,1,4,16)]==[1]*4 and sum(a['first_counts'])==1 and a['risk_counts'][:3]==[1,0,0]
assert a['F_early']==.5 and a['F_late']==.25 and a['E8']==.75 and a['P8']==1 and a['first_event_H']==0 and a['rise']==.5
# Direct exact floor and corner boundaries, conflict and UNKNOWN vetoes.
g={**FLOORS,'closure_status':'EXACT','triangle_failures':0};h={'S2':45,'occupancy_1_4':6/144,'occupancy_5_8':8/144}
assert predicates(g,h)[1:]==(True,True)
for f in FLOORS:
 q=g.copy();q[f]-=1;assert predicates(q,h)[1:]==(False,False)
for f,v in [('S2',44),('S2',96),('occupancy_1_4',6/144+1e-8),('occupancy_5_8',8/144-1e-8)]:
 q=h.copy();q[f]=v;assert predicates(g,q)[1:]==(True,False)
q=g.copy();q['closure_status']='UNKNOWN';assert not predicates(q,h)[1];q=g.copy();q['triangle_failures']=1;assert not predicates(q,h)[1]
# Inject actual placement faults; target equality and target outside both tested.
refs=[{f:0 for f in H} for _ in range(64)];target={f:0 for f in H};shift={f:1 for f in H}
good=calibrate(target,refs);assert good['p']==.5 and good['count']==0
assert calibrate(target,refs,fault='inclusive_band')['count']==16
assert calibrate(shift,refs)['p']==0 and calibrate(shift,refs,fault='tail_direction')['p']==1
wrong_arm=calibrate(target,[{f:1 for f in H} for _ in range(64)]);assert wrong_arm['count']==16 and wrong_arm!=good
assert calibrate(target,[])['undefined'] and calibrate(target,[target])['undefined']
# Actual runner entry point: failed preconditions create no stage directory.
valid=[{'id':a,'trial':673000000,'stage':'blocked','book':1,'language':'en','null':False} for a in ('R_8_0','K0')]
cases=[('empty',[],True,None,'EMPTY'),('missing',valid[:1],True,None,'INVALID_ROLES'),('duplicate',valid+[valid[0]],True,None,'INVALID_ROLES'),('failed',valid,False,None,'FAILED_CONTROL'),('budget',valid,True,DEADLINE,'EXHAUSTED_BUDGET')]
for name,jobs,control,now,want in cases:
 dest=G/('gate_'+name);assert not dest.exists();out=run('gate_'+name,jobs,control,now);assert out['status']==want and not out['generated'] and not dest.exists()
packets=[json.loads(s) for s in (G/'prep/packets.jsonl').open()];rows=[json.loads(s) for s in (G/'prep/rows.jsonl').open()];by={(r['trial'],r['id']):r for r in rows};selected=[]
for arm in ('R_8_0','K0'):
 for corner in (True,False):
  p=next(q for q in packets if q['id']==arm and by[q['trial'],arm]['group_corner']==corner);r=by[p['trial'],arm];assert verify(p)==1027;Hslow=slow_detect(p['S']);assert Hslow==p['H'];gslow=slow_floors(p['S'],Hslow)
  for k,v in gslow.items():assert eq(r[k],v),(k,r[k],v)
  selected.append({'id':arm,'trial':p['trial'],'corner':corner})
tmp=G/'prep_report';tmp.mkdir(exist_ok=True);z=write(rows,tmp);indices=json.loads((tmp/'bootstrap_indices.json').read_text());z2=rebuild(rows,indices);assert z==z2 and render(z2)==(tmp/'TABLES.md').read_text();p1=placement(target,rows);p2=placement2(target,rows);assert p1==p2
receipt={'status':'PASS','all_16_H_exact_fixture':expected,'positive_lag_fixture':'PASS','floor_corner_boundaries':'PASS','faults':{'inclusive_band':True,'tail_direction':True,'wrong_arm':True},'runner_failed_branches':{name:want for name,_,_,_,want in cases},'empty_reference':'undefined','physical_corner_and_noncorner':selected,'report_json_and_markdown_reconstruction':'PASS','placement_reconstruction':'PASS','seconds':time.monotonic()-t}
(D/'FINAL_CONTROLS.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');clock('final_controls_checkpoint');print(json.dumps(receipt),flush=True)
