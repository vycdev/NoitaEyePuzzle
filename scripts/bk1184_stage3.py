from bk1184_common import *
from bk1184_stage1 import grade
def build(stage,name,Lstar=None):
 ip=G/f'inputs/{stage}_{name}_build.json';op=G/f'outputs/{stage}_{name}_build.json';write(ip,dict(stage=stage,host=name,rung=Lstar,L=read(R/'LOOKAHEAD_FREEZE1184.json')['L']));m=child('scripts/bk1184_gatebuild.py',[ip,op],300,f'{stage}_{name}_build');assert m['reason']=='EXIT',m;return read(op)
def null_grade(r,tag):
 if r['status']=='UNSAT':return dict(complete=True,readable=False)
 if r['status']!='SAT':return dict(complete=False,readable=None)
 op=G/f'outputs/read_{tag}.json';mon=child('scripts/bk1184_readability.py',[ROOT/r['output']['path'],op],60,'read_'+tag);assert mon['reason']=='EXIT';sc=read(op);return dict(complete=True,readable=sc['accepted_v3'],A27v3_report_only=sc)
def main():
 clock('stage3_start');dev=read(R/'DEV_LADDER1184.json');powered=dev['powered_hosts'];look=read(R/'LOOKAHEAD_FREEZE1184.json')['L']
 for p in read(G/'outputs/guard_oracles.json')['rows']:
  if bank_certificate(p['spec']['model'],p['spec']['ct']):assert not p['expected']
 if not powered:
  write(R/'OWNER_GATE1184.json',dict(status='NOT_OPENED_WALL',per_plant_counts=[],reason='No NH24/R exposed plant reaches1007/1027.'));clock('stage3_conditional_skip');checkpoint('stage3 no powered host owner gate unopened');return
 op=G/'outputs/readability_prepare.json';m=child('scripts/bk1184_readability.py',['prepare',op],90,'readability_prepare');assert m['reason']=='EXIT';readability=read(op);write(R/'READABILITY1184.json',readability)
 code=[pin(p) for p in sorted((ROOT/'scripts').glob('bk1184_*'))];write(R/'DECODER_FREEZE1184.json',dict(before_fresh_ladder=True,hosts=powered,code=code,binary=pin(active_binary()),bank_guard=pin(R/'BANK_GUARD_THEORY1184.json'),null_detector=pin(G/'independent.dylib'),readability=readability,L=look,caps=dict(crib=600,R=900,equal_plants_nulls=True),rungs=['C24','C12','R'],Lstar_order=['R','C12','C24'],rule='Bothplants>=1007/1027, every residual certified by legal recovered/planted exact reencryption witnesses; bothnulls complete and not readable. No firstplant stop. Caps UNKNOWN. Gate >=3/4 and all4nulls complete unreadable;3/4 called marginal.',no_language_score=True));checkpoint('DECODER_FREEZE1184 before fresh ladder')
 sources={name:build('ladder',name) for name in powered};write(R/'LADDER_INPUT_SEAL1184.json',dict(hosts=sources,before_solving=True));rows=[];qualified={};stage_deadline=START+dt.timedelta(seconds=9000)
 for rung in ('C24','C12','R'):
  stage_rows=[]
  for name in powered:
   for p in sources[name]['rows']:
    for kind in ('plant','null'):
     cap=900 if rung=='R' else 600
     reserve=750 if rung=='R' and qualified else 180
     if (stage_deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+reserve:
      r=dict(status='NOT_RUN_TIME_LIMIT',reason='No complete equal-cap call fits before Stage3deadline with gate closeout reserve.')
     else:r=call(read(ROOT/p['specs'][rung][kind]['path']),cap,f'ladder_{name}_{rung}_{p["case"]}_{kind}')
     v=dict(host=name,case=p['case'],rung=rung,kind=kind,result=r);rows.append(v);stage_rows.append(v);write(R/'LADDER1184.json',dict(rows=rows,qualified=qualified))
  write(R/f'LADDER_OUTPUT_SEAL_{rung}1184.json',dict(rows=stage_rows,sealed_before_grading=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
  for v in stage_rows:
   p=sources[v['host']]['rows'][v['case']];v['grade']=grade(v['result'],read(ROOT/p['packet']['answer']['path'])) if v['kind']=='plant' else null_grade(v['result'],f'ladder_{v["host"]}_{rung}_{v["case"]}')
  for name in powered:
   a=[v for v in stage_rows if v['host']==name];ok=all(v['grade'].get('success',False) if v['kind']=='plant' else v['grade'].get('complete') and not v['grade'].get('readable') for v in a)
   if ok:qualified[name]=rung
  write(R/'LADDER1184.json',dict(rows=rows,qualified=qualified))
 if not qualified:
  write(R/'OWNER_GATE1184.json',dict(status='NOT_OPENED_LADDER_FAILED',per_plant_counts=[],qualified=qualified));clock('stage3_complete',gate='UNOPENED');checkpoint('stage3 fresh ladder no qualified recovery rung');return
 selected=max(qualified,key=lambda n:({'R':3,'C12':2,'C24':1}[qualified[n]],n=='LP'));rung=qualified[selected]
 write(R/'GATE_FREEZE1184.json',dict(before_cases_generated=True,host=selected,rung=rung,code=code,binary=pin(active_binary()),decoder=pin(R/'DECODER_FREEZE1184.json'),plant_seeds=list(range(1184400000,1184400004)),null_seeds=list(range(1184450000,1184450004)),books=[v['book'] for v in read(R/'SOURCES1184.json')['books'][4:8]],cap=900 if rung=='R' else 600,pass_rule='>=3/4 at1007/1027; allresiduals certified equivalent; every recoveredkey exactly reencrypts; all4matchednulls complete with no accepted readabletext. A3/4pass is marginal.',success_freeze='Model/framing/solver/source/books/budget/nulls/readability/successrule frozen before freshcases. Seal all8outputs before opening answers.'));checkpoint('GATE_FREEZE1184 before fresh owner gate')
 pp=build('gate',selected,rung);write(R/'GATE_INPUT_SEAL1184.json',pp);gate_rows=[]
 for p in pp['rows']:
  for kind in ('plant','null'):
   cap=900 if rung=='R' else 600
   if (stage_deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+30:r=dict(status='NOT_RUN_TIME_LIMIT',reason='Stage3deadline does not admit another complete equal-cap call.')
   else:r=call(read(ROOT/p['specs'][rung][kind]['path']),cap,f'gate_{selected}_{rung}_{p["case"]}_{kind}')
   gate_rows.append(dict(case=p['case'],kind=kind,result=r));write(R/'GATE_PROGRESS1184.json',dict(rows=gate_rows,sealed_ungraded=True))
 write(R/'GATE_OUTPUT_SEAL1184.json',dict(rows=gate_rows,sealed_before_answer_reveal=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 for v in gate_rows:v['grade']=grade(v['result'],read(ROOT/pp['rows'][v['case']]['packet']['answer']['path'])) if v['kind']=='plant' else null_grade(v['result'],f'gate_{v["case"]}')
 n=sum(v['grade'].get('success',False) for v in gate_rows if v['kind']=='plant');nullok=all(v['grade'].get('complete') and not v['grade'].get('readable') for v in gate_rows if v['kind']=='null');counts=[v['grade'].get('correct') for v in gate_rows if v['kind']=='plant'];status='PASS' if n>=3 and nullok else 'FAIL'
 write(R/'OWNER_GATE1184.json',dict(status=status,host=selected,rung=rung,per_plant_counts=counts,successes=n,nulls_pass=nullok,marginal=status=='PASS' and n==3,rows=gate_rows,all_outputs_sealed_before_grading=True));clock('stage3_complete',status=status,counts=counts,rung=rung);checkpoint('stage3 fresh ladder and sealed owner gate')
if __name__=='__main__':main()
