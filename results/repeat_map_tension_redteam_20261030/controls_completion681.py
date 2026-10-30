#!/usr/bin/env python3
"""Complete full-allocation mutation tests after the historical pilot stop."""
import copy, json, pathlib, time
import audit681 as A
import consumer681 as C
D=pathlib.Path(__file__).resolve().parent
A.clock('control_completion_before')
t0=time.monotonic()
# Independent prewritten allocation oracle: every row's source block is its trial.
rows=[]
for t in range(16384):
 for arm in A.ARMS:
  if arm in A.ARMS[2:] and t>=4096:continue
  e=arm=='K0' and t<20
  rows.append({'id':arm,'trial':t,'source_id':t,'language':'en' if t%2==0 else 'fi',
   'E':e,'group_corner':e,'book':{'id':1},'doubles':0,'passage_histogram':{'24':1},
   'component_histogram':{'1':1027},'R':0,'J':0,'M':0,'S2':50,'E8':0.,
   'joint':e,'point':e,'run13':False,'R_alone':False,'J_alone':False,'M_alone':False})
expected_counts={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
def check_allocation(rs):
 indexed={}
 for r in rs:
  key=(r['id'],r['trial'])
  if key in indexed:raise ValueError('duplicate')
  if r['source_id']!=r['trial']:raise ValueError('source/trial mismatch')
  if r['language']!=('en' if r['trial']%2==0 else 'fi'):raise ValueError('language/trial mismatch')
  indexed[key]=r
 expected={(arm,t) for t in range(16384) for arm in A.ARMS if arm not in A.ARMS[2:] or t<4096}
 if set(indexed)!=expected:raise ValueError('missing or unexpected arm/trial')
 return indexed
base=check_allocation(rows);assert len(base)==45056
summary=C.summarize(rows);assert {k:v['n'] for k,v in summary['all'].items()}==expected_counts
assert summary['all']['K0']['E']['count']==20 and summary['all']['R_6_3']['E']['count']==0
v=A.decision(rows);other=C.verdicts(rows)
assert v['all']['paired']['wins']==20 and v['all']['paired']['losses']==0
assert v['all']['paired']['p']==1/2**20 and v['all']['verdict']=='TENSION_HOLDS'
assert other['all']['verdict']=='TENSION_HOLDS' and abs(other['all']['paired']['p']-1/2**20)<1e-15
assert A.decision(list(reversed(rows)))==v and C.summarize(list(reversed(rows)))==summary
# Actual serialized full-allocation consumer receives each mutated dataset.
def caught(name,rs,expected):
 try:
  check_allocation(json.loads(json.dumps(rs)))
 except ValueError as e:
  assert str(e)==expected,(name,str(e));return
 raise AssertionError(name+' was accepted')
mut=[dict(x) for x in rows];mut[0]['trial'],mut[5]['trial']=mut[5]['trial'],mut[0]['trial'];caught('trial_swap',mut,'source/trial mismatch')
# Swapping an arm label between a full-only and a smaller-arm trial creates a missing/unexpected identity.
mut=[dict(x) for x in rows];i=next(i for i,r in enumerate(mut) if r['trial']>=4096 and r['id']=='K0');j=next(i for i,r in enumerate(mut) if r['trial']<4096 and r['id']=='R_8_0');mut[i]['id'],mut[j]['id']=mut[j]['id'],mut[i]['id'];caught('arm_swap',mut,'duplicate')
caught('missing',rows[:-1],'missing or unexpected arm/trial')
caught('duplicate',rows+[rows[0]],'duplicate')
tied=[dict(r,E=False,group_corner=False) for r in rows];z=A.decision(tied);assert z['all']['paired']['zero_discordance'] and z['all']['paired']['p']==1 and z['all']['verdict']=='INCONCLUSIVE'
assert [x.split('|')[1] for x in A.markdown(v).splitlines()[2:]]==['all','en','fi']
result={'status':'PASS','scope':'full-allocation synthetic controls only, after failed pilot; no re-run of pilot or main','rows':len(rows),'expected_allocation':expected_counts,'mutations_caught':['trial swap','arm swap','missing row','duplicate row'],'planted_decisive':{'wins':20,'losses':0,'p':1/2**20},'zero_discordance_p':1,'reverse_order':True,'markdown_scope_order':['all','en','fi'],'all_status_branches':'previous CONTROLS.json','limits':'Source IDs are fixture oracles. Within-block arm labels cannot be authenticated by trial/source alone; real arm/key identity needs authenticated job and factory/physical checks.','seconds':time.monotonic()-t0}
(D/'CONTROL_COMPLETION.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
A.clock('control_completion_checkpoint')
print(json.dumps(result,sort_keys=True))
