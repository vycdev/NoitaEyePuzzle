"""Exact historical pins and committed safe reservation metadata, synthetic only."""
from ls1101_common import *
STEPS={1004,*range(1006,1102)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','m69_queue_1082','cd1089','cribdeck_1089','m87_1091','bs1094','banksweep_1094','ot1096','opentree_1096','op1099','openpair_1099','ud1100','unarydeath_1100','/jobcopy/','job_copy','marathon87_1091','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before');status('stage0');files=[]
 old=ROOT/'results/latentbank_1097_20261106'
 for row in read(old/'PINS1097.json')['files']:
  p=ROOT/row['path'];assert sha(p)==row['sha256'],p;files.append(pin(p))
 prior=read(old/'LATENTBANK1097.json');addendum=read(old/'EVALUATOR_ADDENDUM1097.json')
 for row in prior['sources']+[prior['binary']]:
  p=ROOT/row['path']
  if p.name=='lb1097_recount.py':
   assert pin(p)==addendum['evaluator_extensions'][0]['current'];files.append(dict(**pin(p),frozen_sha256=row['sha256'],postfreeze_evaluator_addendum=pin(old/'EVALUATOR_ADDENDUM1097.json')))
  else:assert sha(p)==row['sha256'],p;files.append(pin(p))
 for stem in ['LATENTBANK1097','FAULT_PREMISES1097','GUARD_PREMISES1097','EQUIVALENCE1097','PILOT1097','TIME_TEST1097','RESERVATIONS1097','JOBQUEUE1097']:
  files.append(pin(old/(stem+'.json')))
 for stem in ['notes/LATENTBANK2_20261106.md','notes/LATENTBANK_20261106.md','notes/BANKFIRST_20261106.md','notes/JOINT_PASSAGE_20261106.md','AGENTS.md']:
  files.append(pin(ROOT/stem))
 for proof in read(old/'FAULT_PREMISES1097.json')['proofs']:
  row=proof['input'];assert sha(ROOT/row['path'])==row['sha256'];files.append(pin(ROOT/row['path']))
 write(R/'PINS1101.json',dict(files=files,owner_rule='98% plus proven ciphertext equivalence, exact all-nine re-encryption, >=3/4 fresh frozen plants and unreadable matched nulls',start_utc=START.isoformat(),workers=1,eye_access=False,A27_v3_report_only='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',owned=['scripts/ls1101_*','generated/ls1101','results/latentsupport_1101_20261106','notes/LATENTSUPPORT_20261106.md','notes/pending/step1101_IDEAS_ROWS.md']))
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'", "'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 src=src.replace("subprocess.run(['git', '-c', 'pack.threads=1', 'fetch', 'origin', 'main'], check=True)",'pass')
 exec(compile(src,'corrected1066_safe_metadata1101','exec'),globals());inv=globals()['audit']('1101')
 res=read(old/'RESERVATIONS1097.json');assert res['used_ids']==[] and res['reserved_ids']==list(range(59004,59009))
 assert 'These books remain unused' in (ROOT/'notes/LATENTBANK2_20261106.md').read_text()
 write(R/'RESERVATIONS1101.json',dict(before_generation=True,reserved_ids=res['reserved_ids'],used_ids=[],books=[dict(book=v,role='fresh plant' if i<4 else 'wrong crib') for i,v in enumerate(res['reserved_ids'])],seeds='1101xxxxxx',transfer=dict(from_step=1097,receipt=pin(old/'RESERVATIONS1097.json'),unopened_undownloaded_unused=True),audit={k:v for k,v in inv.items() if k not in ('ids','hashes')},scope='Committed accessible safe metadata only; corrected1066 explicit used_ids/books. Protected running lane namespaces excluded. No unpublished reservation coverage claimed.'))
 clock('stage0_checkpoint',pins=len(files),missing=inv['missing_steps'])
if __name__=='__main__':main()
