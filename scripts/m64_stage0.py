from m64_pin_common import *
import shutil
OLD=ROOT/'results/cyclewalk_geometry_956_20261103'
def main():
 clock('stage0_before');t=time.monotonic()
 paths=['scripts/m63r955_hardfacts.py','scripts/cwg956_basenulls.py','scripts/cwg956_basenull_kernel.cpp','scripts/cwg956_basenull_detect.cpp','scripts/cwg956_independent.py','scripts/cwg956_native.cpp','results/m63_rest_955_20261103/DEPTH955.json','results/marathon63_20261103/PILOT_DISCRIMINATION_CORRECTION.json','results/cyclewalk_geometry_956_20261103/GATE_FREEZE.json']
 p=read(OLD/'PINS.json');write(R/'PINS.json',dict(files={s:dict(sha256=sha(ROOT/s),bytes=(ROOT/s).stat().st_size)for s in paths},packet_path=p['packet_path'],packet_sha256=p['packet_sha256'],packet_not_opened=True))
 for bid in [11,84]:shutil.copyfile(OLD/'generated/books'/f'text{bid}.txt',G/'books'/f'text{bid}.txt')
 shutil.copyfile(OLD/'generated/lm27.npy',G/'lm27.npy')
 subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/m64_pin_native.cpp','-o',str(G/'census956.dylib')],check=True)
 subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp','-o',str(G/'null956.dylib')],check=True)
 charge('stage0_build',time.monotonic()-t)
 from m64_pin_search import solve,compare
 from m64_pin_basenulls import null904
 rows=[]
 for label in ['GATE_GA_0','GATE_GA_0_NULL']:
  inp=read(OLD/'generated/inputs'/f'{label}.json');prior=read(OLD/'generated/outputs'/f'{label}.json');out=solve(inp);audit=compare(inp,out)
  for k in ['model','status','domain','keys_tested','legal','cap','depths','candidates','accepted_indices','selected']:assert prior[k]==out[k],('FAILED_CONTROL',label,k)
  write(G/'outputs'/f'REPLAY_{label}.json',out);rows.append(dict(label=label,exact_replay=True,audit=audit,input_sha256=sha(OLD/'generated/inputs'/f'{label}.json')))
 parent=read(OLD/'generated/inputs/GATE_GA_0.json')['ciphertext'];ans=read(OLD/'generated/answers/GATE_GA_0.json');cert=next(x['certificate']for x in read(OLD/'GATE_NULL_CERTIFICATES.json')['rows']if x['label']=='GATE_GA_0');null,co=null904(parent,cert['seed'],ans['source']['pairs']);assert co==cert and null==read(OLD/'generated/inputs/GATE_GA_0_NULL.json')['ciphertext']
 write(R/'STAGE0.json',dict(label='CONTROLS_PASS',replays=rows,null_builder_exact_replay=True,no_eye_access=True));clock('stage0_checkpoint')
if __name__=='__main__':main()
