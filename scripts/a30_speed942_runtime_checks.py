"""Independent port identity and failed-gate read barrier checks, synthetic paths only."""
from a30_speed942_common import *
import ast

def funcs(path):
 text=Path(path).read_text();return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def check():
 import a30_speed942_eye as eye
 import a30_speed942_longjob as job
 old936=funcs(ROOT/'scripts/a30_legal_gate936_run.py');old939=funcs(ROOT/'scripts/a30_legal4_939_run.py');new=funcs(ROOT/'scripts/a30_speed942_generator.py');rows=[]
 for name in ['framed','geometry']:assert new[name]==old936[name]==old939[name]
 # Compare renamed functions structurally, and exact frozen schedule expressions.
 for suffix,old in [('936',old936),('939',old939)]:assert new['null'+suffix].replace("name='null"+suffix+"'","name='null'")==old['null']
 oldbuilder=funcs(ROOT/'scripts/a30_legal4_939_builder.py');newbuilder=funcs(ROOT/'scripts/a30_speed942_builder.py')
 for name in ['source','project','groups','mapmetrics','covered','partition']:assert oldbuilder[name]==newbuilder[name]
 assert sha(R/'MAP_COORDINATES.json')==sha(OLD936/'MAP_COORDINATES.json')==sha(OLD939/'MAP_COORDINATES.json')
 original_verify=eye.verify;original_job_verify=job.verify;eye.verify=lambda rule:None;job.verify=lambda rule:None
 try:
  for rule in RULES:
   base=G/f'barrier/{rule}';base.mkdir(parents=True,exist_ok=True);forbidden=base/'SYNTHETIC_PARENT_MUST_NOT_BE_OPENED.json';forbidden.write_text('deliberately invalid; should never be opened')
   blocked=False
   try:eye.execute(rule,forbidden,base/'missing_gate',base/'attempt',workers=1)
   except(FileNotFoundError,AssertionError):blocked=True
   assert blocked and not (base/'attempt/PARENT_READ_STARTED.json').exists()and not(base/'attempt/PARENT.json').exists()
   rows.append(dict(rule=rule,failed_gate_blocks_parent_read=True,config_byte_identical=sha(R/f'GATE_CONFIG_{rule}.json')==sha(oldroot(rule)/f'GATE_CONFIG_{rule}.json'),original_eye_null_seeds=eye.SEEDS[rule],test_parent='synthetic invalid marker only'))
 finally:eye.verify=original_verify;job.verify=original_job_verify
 write(R/'RUNTIME_CHECKS.json',dict(label='PASS',rows=rows,both_null_schedules_ast_identical=True,source_and_framing_functions_ast_identical=True,map_coordinates_identical=True,gate_cases_generated=False))
if __name__=='__main__':stage('stage4_runtime_checks',check)
