import subprocess,hashlib,time,json
from step184 import G, P,clock,save
clock('independent_scatter_delta_start');t=[]
for i in range(8):
 clock(f'independent_{i}_start');src=G/f'input_{i}_0.txt';out=G/f'independent_{i}.txt';start=time.monotonic()
 with src.open('rb') as f,out.open('wb') as o:subprocess.run([str(G/'verifier'),'delta'],stdin=f,stdout=o,stderr=subprocess.DEVNULL,check=True)
 t.append(time.monotonic()-start);assert out.read_bytes()==(G/f'rows_{i}_0.txt').read_bytes();clock(f'independent_{i}_checkpoint')
save('INDEPENDENT_VERIFICATION.json',dict(neighbourhoods=8,all_candidates_exact_train_all_and_ciphertext=True,method='separate Delta and inverse-scatter physical deck',seconds=t,source_sha256=hashlib.sha256((P/'step184_verify.cpp').read_bytes()).hexdigest()));clock('independent_scatter_delta_checkpoint')
