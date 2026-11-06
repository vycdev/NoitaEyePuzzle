"""Pin exact authorized inputs; inventory only committed safe source metadata."""
from lb1097_common import *
STEPS={1004,*range(1006,1098)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','m69_queue_1082','cd1089','cribdeck_1089','m87_1091','bs1094','banksweep_1094','ot1096','opentree_1096','/jobcopy/','job_copy','marathon87_1091','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before');status('stage0')
 old=read(ROOT/'results/latentbank_1095_20261106/PINS1095.json');files=[]
 for row in old['files']+old['packets']:
  p=ROOT/row['path'];assert sha(p)==row['sha256'],p;files.append(pin(p))
 for stem in ['LATENTBANK1095','CONTROL_FAILURE1095','REPAIR1095','JOBQUEUE1095','RESERVATIONS1095','REDUCED_CONTROLS1095','FULL_CONTROLS1095','FAULT_CONTROLS1095','BUILD1095']:
  files.append(pin(ROOT/'results/latentbank_1095_20261106'/(stem+'.json')))
 prior=read(ROOT/'results/latentbank_1095_20261106/LATENTBANK1095.json')
 for row in prior['sources']+[prior['binary']]:
  p=ROOT/row['path'];assert sha(p)==row['sha256'];files.append(pin(p))
 for rep in range(4):
  for origin in range(5):files.append(pin(ROOT/f'generated/lb1095/control/reduced{rep}_origin{origin}_r1.input.json'))
 for p in ['notes/LATENTBANK_20261106.md','notes/BANKFIRST_20261106.md']:
  files.append(pin(ROOT/p))
 write(R/'PINS1097.json',dict(start_utc=START.isoformat(),files=files,workers=1,eye_access=False,live_job_access='status only',owner_rule='98% plus proven ciphertext equivalence; >=3/4 fresh frozen plants; exact all-body re-encryption; unreadable matched nulls',A27_v3='report-only cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',owned=['scripts/lb1097_*','generated/lb1097','results/latentbank_1097_20261106','notes/LATENTBANK2_20261106.md','notes/pending/step1097_IDEAS_ROWS.md']))
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'", "'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 src=src.replace("subprocess.run(['git', '-c', 'pack.threads=1', 'fetch', 'origin', 'main'], check=True)",'pass')
 exec(compile(src,'corrected1066_safe_metadata_audit1097','exec'),globals());inv=globals()['audit']('1097')
 res=read(ROOT/'results/latentbank_1095_20261106/RESERVATIONS1095.json');assert res['used_ids']==[] and res['reserved_ids']==list(range(59004,59009))
 # Prior exact committed disposition confirms no book opened or downloaded.
 note=(ROOT/'notes/LATENTBANK_20261106.md').read_text();assert 'None was downloaded, opened or used.' in note
 chosen=res['reserved_ids']
 write(R/'RESERVATIONS1097.json',dict(before_generation=True,required_steps=sorted(STEPS),reserved_ids=chosen,used_ids=[],books=[dict(book=v,role='fresh plant' if i<4 else 'wrong crib') for i,v in enumerate(chosen)],seeds='1097xxxxxx',transfer=dict(from_step=1095,receipt=pin(ROOT/'results/latentbank_1095_20261106/RESERVATIONS1095.json'),confirmed_unopened_undownloaded_unused=True),audit={k:v for k,v in inv.items() if k not in ('ids','hashes')},scope='Accessible committed metadata only, corrected1066 explicit books/used_ids filter. Protected namespaces excluded before any content read; no unpublished running lane audit claimed. Prior1095 reservations transferred, not fresh sampled IDs.'))
 clock('stage0_checkpoint',pins=len(files),reserved=chosen,missing=inv['missing_steps'])
if __name__=='__main__':main()
