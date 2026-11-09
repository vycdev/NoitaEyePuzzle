"""Ordered absorbing tail, with no duplicate call after an exact root exclusion."""
from s3c1230_decode import *
def tail():
 if (R/'RELEASE_ROOT_FREEZE1230.json').exists()and not(R/'RELEASE_ROOT_PILOT1230.json').exists():
  from s3c1230_release_supplement import supplement
  supplement()
 clock('stage4_start',True);stage=read(R/'STAGE1_1230.json');byname={x['name']:x for x in stage['rows']};order=[(6,3),(6,2),(13,2),(13,3),(2,1),(2,2),(2,3)];deferred=[];rows=[]
 dump('TAIL_FREEZE1230',dict(utc=utc(),order=order,priority='Seven1226deferred variants before literalpair-release tail, ordered by prior powered-pilot time within families. Every new R_S3pilot andgate has its own pushedfreeze.',root_rule='An all16orientation necessary-root rejection logically proves R_S3UNSAT. Synthetic pilots/gates can measure solverpower but no redundant actualEyeRcall is launched for that excluded model. Historical capped R results remainUNKNOWN.',deadline=CUTOFF.isoformat(),model=pin(ROOT/'scripts/s3c1230_prefilter_solver.py'),code=pin(ROOT/'scripts/s3c1230_tail.py')));checkpoint('absorbing tail ordered S3 pilots and gates freeze')
 for i,r in order:
  d=next(d for d in hosts()if d['index']==i and d['transport_round']==r);tag='tail_'+d['name'];clock('next_tail:'+tag)
  if (CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()<615:
   deferred.append(dict(name=d['name'],stage='R_S3_PILOT',cap=600,reason='Full600snextpilot plus15slaunch cannot fit before25mincloseout.'));continue
  p=pilot(d,tag,CUTOFF);row=dict(name=d['name'],pilot=p)
  if p['POWERED']:
   reserve_eye=byname[d['name']]['verdict']=='SURVIVES';g=gate(d,tag,p,CUTOFF,reserve_eye=reserve_eye);row['gate']=g
   if g['status']=='PASS':
    if reserve_eye:
     if actual(d,tag,CUTOFF):dump('TAIL1230',dict(rows=rows+[row],deferred=deferred,STOP_FOR_TEXT_REVIEW=True));return
    else:row['Eye_R_S3']='EXACT_UNSAT_BY_ALL16_ROOT_CERTIFICATES_NO_NUMERICAL_REPEAT'
   if any(x['status']=='UNRUN_TIME_LIMIT'for x in g['plants']+g['nulls']):deferred.append(dict(name=d['name'],stage='GATE_REMAINDER',cap=p['gate_cap'],reason='Oneor more fullcalls didnotfit; noPASS and noEyesubmission.'))
  rows.append(row);dump('TAIL_PROGRESS1230',dict(utc=utc(),rows=rows,deferred=deferred))
 if (CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()>=615:
  from s3c1230_literal import run
  run()
 else:deferred.append(dict(name='SWAP_T1_literalpair_S2c_release',stage='PILOT',cap=600,Eye_cap=1800,reason='Nextfull600spilot cannotfit before25mincloseout; no gate orEye call generated.'))
 if any(x['verdict']=='SURVIVES'for x in stage['rows']):deferred.append(dict(stage='SECOND_ROUND_TRANSPORT_LAWS',reason='Proceed onlyafter precedingseven variants andliteralpair call; newlawneeds freshfreeze/pilot/gate.'))
 dump('TAIL1230',dict(utc=utc(),rows=rows,deferred=deferred));dump('REQUEST_DRAFT_1230',dict(utc=utc(),status='UNSUBMITTED',owner='lane3 owns jobline; no jobsubmission',requests=deferred));checkpoint('absorbing tail and unsubmitted full-cap requests')
if __name__=='__main__':tail()
