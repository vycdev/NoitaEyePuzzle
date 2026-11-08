from nf1192_common import *
from nf1192_controls import spec_for,grade
def admit(rows,cap,label,reserve=0,minutes=110):
 remaining=(START+dt.timedelta(minutes=minutes)-dt.datetime.now(dt.timezone.utc)).total_seconds()
 row=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),block=label,rows=rows,cap=cap,worst_case_seconds=rows*cap,reserve_seconds=reserve,remaining_stage_seconds=remaining,admitted=remaining>=rows*cap+reserve+10)
 with (R/'BUDGET1192.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 return row['admitted']
def main():
 clock('stage2_start');passing=read(R/'CONTROLS1192.json')['N']=='PASS';engines=['A','N'] if passing else ['A'];pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets']
 write(R/'PILOT_FREEZE1192.json',dict(before_pilot=True,engines=engines,rungs=['H','R'],plant=0,pilot_rows=2*len(engines),pilot_cap=60,selected_rows=4,selected_cap=300,crib_rows=8,crib_cap=300,total_worst_seconds=60*2*len(engines)+12*300,pick_rule='For each H and R separately choose an engine that solved; if both or neither solved use max_depth, ties A. Depth counts naming and action decisions and is a search diagnostic, not recovered letters. No answer score selects an engine.',crib_order=['C8','G24','G12','C4'],skip='Skip G12 if G24 capped on both plants; skip C4 if C8 capped on both plants.'))
 assert admit(2*len(engines),60,'pilot_H_R',3600);a=read(ROOT/pp[0]['packet']['answer']['path']);pilot=[]
 for eng in engines:
  for rung in ('H','R'):
   r=call(spec_for(a,rung,eng),60,f'pilot_{eng}_{rung}');r['grade']=grade(r,a);pilot.append(dict(engine=eng,rung=rung,case=0,result=r));write(R/'PILOT1192.json',dict(rows=pilot))
 picks={}
 for rung in ('H','R'):
  vv=[v for v in pilot if v['rung']==rung];picks[rung]=max(vv,key=lambda v:(v['result']['status']=='SAT',v['result'].get('max_depth',0),v['engine']=='A'))['engine']
 write(R/'PICK_FREEZE1192.json',dict(before300s=True,picks=picks,rule=read(R/'PILOT_FREEZE1192.json')['pick_rule']));rows=[]
 assert admit(4,300,'selected_H_R_block',2400)
 for rung in ('H','R'):
  for p in pp:
   a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,rung,picks[rung]),300,f'dev_{rung}_{p["case"]}');r['grade']=grade(r,a);r['ms_per_node']=1000*r['seconds']/max(1,r['nodes']) if 'seconds' in r else None;rows.append(dict(engine=picks[rung],case=p['case'],rung=rung,result=r));write(R/'DEVELOPMENT1192.json',dict(rows=rows,picks=picks))
 skipped=[]
 for rung in ('C8','G24','G12','C4'):
  stronger={'G12':'G24','C4':'C8'}.get(rung);vv=[v for v in rows if v['rung']==stronger]
  if stronger and len(vv)==2 and all(v['result']['status']=='CAPPED' for v in vv):skipped.append(dict(rung=rung,reason=f'{stronger} capped on both plants under the frozen skip rule'));continue
  assert admit(2,300,rung+'_block')
  for p in pp:
   a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,rung,'A'),300,f'dev_{rung}_{p["case"]}');r['grade']=grade(r,a);r['ms_per_node']=1000*r['seconds']/max(1,r['nodes']) if 'seconds' in r else None;rows.append(dict(engine='A',case=p['case'],rung=rung,result=r));write(R/'DEVELOPMENT1192.json',dict(rows=rows,picks=picks,skipped=skipped))
 powered=sorted({v['rung'] for v in rows if v['result']['grade']['success']});costs={v['rung']:v for v in read(R/'RUNGS1192.json')['rows']};usable=[r for r in powered if costs[r]['usable'] and costs[r]['menu_cost']<costs['C12']['menu_cost']];chosen=min(usable,key=lambda r:(r!='R',costs[r]['menu_cost'],costs[r]['letters'],r)) if usable else 'C12';engine=picks['R'] if chosen=='R' else 'A'
 old=read(ROOT/'results/phaseprop_1191_20261108/DEVELOPMENT1191.json')['rows'];old+=read(ROOT/'results/phaseprop_1191_20261108/SCALING1191.json')['rows'];old=[v for v in old if v['rung'] in ('C12','H','R')]
 write(R/'DEVELOPMENT1192.json',dict(rows=rows,picks=picks,skipped=skipped,powered_rungs=powered,Lstar=chosen,engine=engine,menu_cost=costs[chosen]['menu_cost'],prior1191=old,gate_required=chosen!='C12'))
 clock('stage2_complete',powered=powered,Lstar=chosen);checkpoint('stage2 unchanged-packet naming pilot and shorter-crib ladder')
if __name__=='__main__':main()
