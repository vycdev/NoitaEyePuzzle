import json,pathlib,hashlib,sys
import numpy as np
import audit
D=pathlib.Path(__file__).parent

def finalize(path):
 result=[]; manifest=[]
 for n in (32,64):
  for file in (path/f'n{n}.npz',path/f'n{n}.json'):
   b=file.read_bytes();manifest.append({'name':file.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
  audit.audit(path,n,min(64,len(np.load(path/f'n{n}.npz')['p_e'])))
  cells=json.loads((path/f'n{n}.json').read_text()); assert len(cells)==3 and all(z['n']==n and z['B']>0 for z in cells);result.extend(cells)
 decision={str(n):all(x['lower95']>=.8 for x in result if x['n']==n) for n in (32,64)}
 return {'cells':result,'all_arm_pass':decision,'exports':manifest}
if __name__=='__main__':
 path=D/'generated'/sys.argv[1];out=finalize(path);(path/'FINAL.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['all_arm_pass']))
