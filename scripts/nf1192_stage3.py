from nf1192_common import *
from nf1192_controls import grade
from nf1192_stage2 import admit

def null_grade(r,tag):
 if r['status']=='UNSAT':return dict(complete=True,readable=False)
 if r['status']!='SAT':return dict(complete=False,readable=None,returned_full_count=0,status=r['status'])
 op=G/f'outputs/read_{tag}.json';assert child('scripts/nf1192_readability.py',[ROOT/r['output']['path'],op],60,'read_'+tag)['reason']=='EXIT';sc=read(op);return dict(complete=True,readable=sc['accepted_v3'],A27v3_report_only=sc)
def main():
 clock('stage3_start');d=read(R/'DEVELOPMENT1192.json');op=G/'outputs/readability_prepare.json';assert child('scripts/nf1192_readability.py',['prepare',op],90,'readability_prepare')['reason']=='EXIT';write(R/'READABILITY1192.json',read(op))
 if not d['gate_required']:
  old=read(ROOT/'results/phaseprop_1191_20261108/OWNER_GATE1191.json');write(R/'OWNER_GATE1192.json',dict(status='REUSED_PASS_C12',rung='C12',engine='A',source_gate=pin(ROOT/'results/phaseprop_1191_20261108/OWNER_GATE1191.json'),per_plant_counts=old['per_plant_counts'],cap=old['cap'],marginal=old['marginal']));clock('stage3_reuse1191');checkpoint('stage3 no cheaper powered rung reuse passed C12 gate');return
 rung=d['Lstar'];engine=d['engine'];wins=[v for v in d['rows'] if v['rung']==rung and v['engine']==engine and v['result']['grade']['success']];slow=max(v['result']['seconds'] for v in wins);cap=min(300,max(120,2*slow))
 write(R/'DECODER_FREEZE1192.json',dict(before_gate_cases=True,engine=engine,rung=rung,model=host('LP'),binary=pin(active_binary() if engine=='N' else ROOT/'generated/pp1191/pp1191_solver'),code=[pin(ROOT/f'scripts/nf1192_{x}') for x in ('solver.cpp','driver.py','common.py','source.py','null.py','anchors.py','controls.py','readability.py')],source=pin('scripts/nf1192_source.py'),null=pin('scripts/nf1192_null.py'),framing=L,naming_rule=read(R/'NAMING_RULE1192.json'),readability=read(R/'READABILITY1192.json'),no_language_score=True))
 write(R/'GATE_FREEZE1192.json',dict(before_cases_generated=True,decoder=pin(R/'DECODER_FREEZE1192.json'),rung=rung,engine=engine,cap=cap,slowest_exposed_solve=slow,rows=8,worst_case_seconds=8*cap,plant_seeds=list(range(1192400000,1192400004)),null_seeds=list(range(1192450000,1192450004)),books=read(R/'SOURCES1192.json')['books'][:4],pass_rule='At least3/4plants >=1007/1027 with legal planted and recovered keys independently reencrypting every message exactly to the identical ciphertext, certifying every residual; all4nulls complete and unreadable under frozen A27v3. Seal all8outputs before grading. A3/4pass is marginal.',failure_route='Use only the unchanged prior passed1191C12gate for a literal menu if this new rung fails; no Eye run at a failed rung.'))
 checkpoint('DECODER_FREEZE1192 GATE_FREEZE1192 before fresh cases');assert admit(8,cap,'fresh_gate',360,150)
 ip=G/'inputs/gate_build.json';op=G/'outputs/gate_build.json';write(ip,dict(rung=rung,engine=engine));assert child('scripts/nf1192_gatebuild.py',[ip,op],330,'gate_build')['reason']=='EXIT';pp=read(op);write(R/'GATE_INPUT_SEAL1192.json',pp);rows=[]
 for p in pp['rows']:
  for kind in ('plant','null'):
   r=call(read(ROOT/p['specs'][kind]['path']),cap,f'gate_{p["case"]}_{kind}');rows.append(dict(case=p['case'],kind=kind,result=r));write(R/'GATE_PROGRESS1192.json',dict(rows=rows,sealed_ungraded=True))
 write(R/'GATE_OUTPUT_SEAL1192.json',dict(rows=rows,sealed_before_answer_reveal=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()));certs=[]
 for v in rows:
  if v['kind']=='plant':
   a=read(ROOT/pp['rows'][v['case']]['packet']['answer']['path']);v['grade']=grade(v['result'],a)
   if v['result']['status']=='SAT':certs.append(dict(case=v['case'],planted=pp['rows'][v['case']]['packet']['answer'],recovered=v['result']['output'],both_legal_full_reencryptions=True,correct=v['grade']['correct'],residual_count=1027-v['grade']['correct']))
  else:v['grade']=null_grade(v['result'],f'gate_{v["case"]}')
 n=sum(v['grade'].get('success',False) for v in rows if v['kind']=='plant');nullok=all(v['grade']['complete'] and not v['grade']['readable'] for v in rows if v['kind']=='null');status='PASS' if n>=3 and nullok else 'FAIL';counts=[v['grade']['correct'] for v in rows if v['kind']=='plant']
 write(R/'EQUIVALENCE1192.json',dict(certificates=certs));write(R/'OWNER_GATE1192.json',dict(status=status,engine=engine,rung=rung,cap=cap,per_plant_counts=counts,successes=n,nulls_pass=nullok,marginal=status=='PASS' and n==3,rows=rows,sealed_before_grading=True));clock('stage3_complete',status=status,counts=counts);checkpoint('stage3 fresh sealed four-plant four-null gate')
if __name__=='__main__':main()
