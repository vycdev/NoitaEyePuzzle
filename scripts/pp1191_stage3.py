from pp1191_common import *
from pp1191_controls import grade
from pp1191_stage2 import admit

def null_grade(r,tag):
 if r['status']=='UNSAT':return dict(complete=True,readable=False,readable_count=0)
 if r['status']!='SAT':return dict(complete=False,readable=None,returned_full_count=0,singleton_cells=r.get('singleton_cells'),solved_horizon=r.get('solved_horizon'),status=r['status'])
 op=G/f'outputs/read_{tag}.json';mon=child('scripts/pp1191_readability.py',[ROOT/r['output']['path'],op],60,'read_'+tag);assert mon['reason']=='EXIT';sc=read(op)
 return dict(complete=True,readable=sc['accepted_v3'],readable_count=int(sc['accepted_v3']),A27v3_report_only=sc)

def main():
 clock('stage3_start');dev=read(R/'DEVELOPMENT1191.json')
 if not dev['powered']:
  write(R/'OWNER_GATE1191.json',dict(status='NOT_OPENED_WALL',per_plant_counts=[],marginal=False,reason='Neither C12 nor R exposed plant reaches 1007/1027 with an exact legal re-encryption. Fresh reserved plants/nulls remain ungenerated.'))
  clock('stage3_conditional_skip');checkpoint('stage3 no powered C12 R gate unopened LP decoder line rests');return
 engine=dev['strongest_engine'];rung=dev['hardest_powered_rung'];wins=[v for v in dev['rows']+([dev['other_R']] if dev.get('other_R') else []) if v['engine']==engine and v['rung']==rung and v['result'].get('grade',{}).get('success')]
 cap=min(360,max(180,2*max(v['result']['seconds'] for v in wins)))
 op=G/'outputs/readability_prepare.json';assert child('scripts/pp1191_readability.py',['prepare',op],90,'readability_prepare')['reason']=='EXIT';write(R/'READABILITY1191.json',read(op))
 code=[pin(p) for p in sorted((ROOT/'scripts').glob('pp1191_*'))]+[pin(p) for p in ['scripts/m101_1175_source.py','scripts/sd1151_common.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/rt1065_screen.py','scripts/rt1065_controls.py','scripts/cm1164_inputs.py','scripts/rt1065_native.cpp','scripts/m101_1175_limit.py','scripts/mf1188_bounds.py']]
 write(R/'DECODER_FREEZE1191.json',dict(before_gate_cases=True,engine=engine,rung=rung,model=host('LP'),binary=pin(active_binary()),null_detector=pin(G/'independent.dylib'),code=code,copy_anchor_rule=read(R/'COPY_ANCHORS1191.json'),readability=read(R/'READABILITY1191.json'),source=pin(ROOT/'scripts/pp1191_source.py'),null=pin(ROOT/'scripts/pp1191_null.py'),framing=L,no_language_score=True))
 write(R/'GATE_FREEZE1191.json',dict(before_cases_generated=True,decoder=pin(R/'DECODER_FREEZE1191.json'),engine=engine,rung=rung,cap=cap,rows=8,worst_case_seconds=8*cap,slowest_exposed_solve=max(v['result']['seconds'] for v in wins),plant_seeds=list(range(1191400000,1191400004)),null_seeds=list(range(1191450000,1191450004)),books=read(R/'SOURCES1191.json')['books'][:4],pass_rule='At least3/4 plants >=1007/1027; both planted/recovered legal keys exactly reencrypt same full packet, certifying every residual; all4 nulls complete and unreadable by frozen A27v3. A3/4 pass is marginal. Capped nulls keep returned count and cannot qualify. Seal all8 outputs before grading.'))
 checkpoint('DECODER_FREEZE1191 GATE_FREEZE1191 before reserved fresh cases')
 assert admit(8,cap,'owner_gate_block',180,170),'Full frozen gate does not fit Stage3 boundary'
 ip=G/'inputs/gate_build.json';op=G/'outputs/gate_build.json';write(ip,dict(engine=engine,rung=rung));assert child('scripts/pp1191_gatebuild.py',[ip,op],300,'gate_build')['reason']=='EXIT';pp=read(op);write(R/'GATE_INPUT_SEAL1191.json',pp);rows=[]
 for p in pp['rows']:
  for kind in ('plant','null'):
   r=call(read(ROOT/p['specs'][kind]['path']),cap,f'gate_{p["case"]}_{kind}');rows.append(dict(case=p['case'],kind=kind,result=r));write(R/'GATE_PROGRESS1191.json',dict(rows=rows,sealed_ungraded=True))
 write(R/'GATE_OUTPUT_SEAL1191.json',dict(rows=rows,sealed_before_answer_reveal=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 for v in rows:v['grade']=grade(v['result'],read(ROOT/pp['rows'][v['case']]['packet']['answer']['path'])) if v['kind']=='plant' else null_grade(v['result'],f'gate_{v["case"]}')
 n=sum(v['grade'].get('success',False) for v in rows if v['kind']=='plant');nullok=all(v['grade'].get('complete') and not v['grade'].get('readable') for v in rows if v['kind']=='null');counts=[v['grade'].get('correct') for v in rows if v['kind']=='plant'];status='PASS' if n>=3 and nullok else 'FAIL'
 write(R/'OWNER_GATE1191.json',dict(status=status,engine=engine,rung=rung,cap=cap,per_plant_counts=counts,successes=n,nulls_pass=nullok,marginal=status=='PASS' and n==3,rows=rows,all_outputs_sealed_before_grading=True));clock('stage3_complete',status=status,counts=counts);checkpoint('stage3 sealed fresh four-plant four-null owner gate')
if __name__=='__main__':main()
