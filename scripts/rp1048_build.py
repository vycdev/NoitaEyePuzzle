from rp1048_common import *
import numpy as np
clock('stage1_build_start')
books=read(R/'RESERVATIONS1048.json')['selected'];models={}
for a in [27,30]:
 text=''.join(Path(b['normalized']['path']).read_text()for b in books if b['A']==a and b['role']=='calibration')
 counts=collections.Counter(text);f=np.array([counts[c]+1 for c in ALPH[a]],dtype=float);f/=f.sum();models[str(a)]=dict(probabilities=f.tolist(),letters=len(text),books=[b['book']for b in books if b['A']==a and b['role']=='calibration'])
 (G/f'model_A{a}.txt').write_text(' '.join(map(repr,f.tolist()))+'\n')
 for model in ['CL','A4']:
  if model=='CL':
   data=bytearray()
   for z in range(a):
    for v in range(a):data.extend(actions(a,[v]*4)[z])
  else:
   data=bytearray(v for x,k in itertools.product(range(a),repeat=2)for row in actions(a,[x,k,0,0],'A4')for v in row)
  (G/f'tables/{model}_A{a}.dest').write_bytes(data)
write(R/'LETTER_MODELS1048.json',models)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rp1048_predict.cpp'),'-framework','Accelerate','-o',str(G/'predict')],check=True)
write(R/'BUILD1048.json',dict(binary=pin(G/'predict'),source=pin(ROOT/'scripts/rp1048_predict.cpp'),tables=[pin(p)for p in sorted((G/'tables').glob('*.dest'))],workers=1,threads=1))
clock('stage1_build_complete')
