from alph967_common import *
import ast
def main():
 clock('stage0_before')
 pins=['scripts/c1k1_eye_frame933.py','scripts/m64_pin_basenulls.py','scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp','scripts/m65_verify.py','scripts/m63_models.py','scripts/m63r955_gxmodels.py','scripts/m65_hist956_models.py','scripts/m62_models.py','scripts/m64_models.py','scripts/m65_models.py','scripts/m60_models.py','scripts/m61b_models.py','scripts/a27_speed946_engine.cpp','scripts/a27_speed946_reference.py','scripts/a27_speed946_native.py','results/marathon64_20261103/PINS.json','results/joint_long_964_20261103/QUEUE964.md']
 slot=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip();tail=subprocess.check_output(['tail','-n','12','/Users/vycdev/eyeloop/longjob/job.log'],text=True)
 assert 'running'in slot, 'Terminal slot requires Stage0b collector before proceeding'
 old=read(ROOT/'results/marathon64_20261103/PINS.json');expected='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';assert old['packet_sha256']==expected
 # Pin metadata only. The actual packet is authenticated only after pushed Eye freeze.
 write(R/'PINS.json',dict(files={p:sha(ROOT/p)for p in pins},packet_path=old['packet_path'],packet_sha256=expected,packet_content_accessed=False,packet_sha_checked_against_historical_receipt=True,slot=slot,log_tail=tail,one_numerical_worker=True))
 src=(ROOT/'scripts/m64_pin_basenulls.py').read_text().replace('from m64_pin_common import *','from alph967_common import *').replace('null956.dylib','null967.dylib')
 (ROOT/'scripts/alph967_nulls.py').write_text(src.rstrip()+'\n')
 for suffix in ['kernel','detect']:(ROOT/f'scripts/alph967_null_{suffix}.cpp').write_bytes((ROOT/f'scripts/m64_pin_basenull_{suffix}.cpp').read_bytes())
 tree=ast.parse((ROOT/'scripts/m65_verify.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='certcheck')
 (ROOT/'scripts/alph967_nullcheck.py').write_text('from alph967_common import *\n'+ast.unparse(node)+'\n')
 # Freeze source copies, never invoke a historical runner or common module.
 for src,dst in [('a27_speed946_engine.cpp','short.cpp'),('a27_speed946_reference.py','shortref.py')]:
  text=(ROOT/'scripts'/src).read_text().replace('from a27_speed946_common import *','from alph967_common import *')
  (ROOT/'scripts'/('alph967_'+dst)).write_text(text)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/alph967_null_kernel.cpp','scripts/alph967_null_detect.cpp','-o',str(G/'null967.dylib')],check=True)
 # Independent synthetic framing consumer and mutations; no test packet generated.
 x=[[0]*n for n in L]
 def grow(node,start):
  if isinstance(node,int):ids,end,children=[node],L[node],[]
  else:ids,end,children=node
  for b in ids:
   for t in range(start,end):x[b][t]=(t+7*ids[0])%83
  for child in children:grow(child,end)
 grow(TOPO,0);validate_framing(x)
 caught=0
 for b in range(1,9):
  y=[r[:]for r in x];y[b][0]=(y[b][0]+1)%83
  try:validate_framing(y)
  except AssertionError:caught+=1
 assert caught==8
 write(R/'STAGE0.json',dict(label='CONTROLS_PASS',synthetic_framing_mutants_caught=caught,packet_authentication_deferred_to_precommitted_stage3=True,slot=slot,log_tail=tail,stage0b='NOT_APPLICABLE_RUNNING',disclosures=['Initial read-only discovery launched six administrative shells concurrently; no numerical workers then. Subsequent tools serial.','Initial filename-only discovery over scripts/results was broader than exact-path preference. No scratch/private/historical-answer content opened or hashed.']))
 clock('stage0_checkpoint')
if __name__=='__main__':stage('stage0',main)
