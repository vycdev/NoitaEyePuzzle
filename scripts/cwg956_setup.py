from cwg956_common import *
import shutil
OLD=ROOT/'results/marathon63_20261103';REST=ROOT/'results/m63_rest_955_20261103'
def stage0():
 clock('stage0_before');pins={}
 paths=[ROOT/'scripts'/('m63r955_'+x)for x in ['models.py','gxmodels.py','gxnative.cpp','gxindependent.py','nulls.py','null_kernel.cpp','null_detect.cpp','independent.py']]+[REST/x for x in ['DEPTH955.json','GX_PROPOSALS.json','GATE955_GX_GXV.md','GATE955_GX_GXW.md','GATE955_GX_GXR.md','GATE955_GX_GXH.md']]+[OLD/x for x in ['PILOT_DISCRIMINATION_CORRECTION.json','EYE_ADAPTER_REPAIR_FREEZE.json','GATE_FREEZE.json']]
 for p in paths:pins[str(p.relative_to(ROOT))]=dict(sha256=sha(p),bytes=p.stat().st_size)
 repair=read(OLD/'EYE_ADAPTER_REPAIR_FREEZE.json');write(R/'PINS.json',dict(files=pins,packet_path=repair['cache_path'],packet_sha256=repair['expected_packet_sha256'],packet_not_opened=True))
 t=time.monotonic()
 subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/cwg956_basenative.cpp','-o',str(G/'base956.dylib')],check=True)
 subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/cwg956_basenull_kernel.cpp','scripts/cwg956_basenull_detect.cpp','-o',str(G/'null956.dylib')],check=True)
 charge('stage0_build',time.monotonic()-t)
 for bid in [11,84]:
  src=REST/'generated/books'/f'text{bid}.txt'
  if not src.exists():src=OLD/'generated/books'/f'text{bid}.txt'
  shutil.copyfile(src,G/'books'/f'text{bid}.txt')
 from cwg956_basesearch import solve,compare
 from cwg956_basenulls import null904
 rows=[]
 for label in ['GATE_G1_0','GATE_G1_0_NULL']:
  inp=read(OLD/'generated/inputs'/f'{label}.json');prior=read(OLD/'generated/outputs'/f'{label}.json');out=solve(inp);audit=compare(inp,out)
  for k in ['model','status','domain','keys_tested','legal','cap','depths','candidates','accepted_indices','selected']:assert prior[k]==out[k],('FAILED_CONTROL',label,k)
  rows.append(dict(label=label,exact_replay=True,audit=audit,input_sha256=sha(OLD/'generated/inputs'/f'{label}.json'),output_sha256=sha(OLD/'generated/outputs'/f'{label}.json')))
 parent=read(OLD/'generated/inputs/GATE_G1_0.json')['ciphertext'];ans=read(OLD/'generated/answers/GATE_G1_0.json');cert=next(x['certificate']for x in read(OLD/'GATE_NULL_CERTIFICATES.json')['rows']if x['label']=='GATE_G1_0');null,co=null904(parent,cert['seed'],ans['source']['pairs']);assert co==cert and null==read(OLD/'generated/inputs/GATE_G1_0_NULL.json')['ciphertext']
 write(R/'STAGE0.json',dict(label='CONTROLS_PASS',replays=rows,null_builder_exact_replay=True,no_eye_access=True));clock('stage0_checkpoint')
if __name__=='__main__':runstage('stage0',stage0)
