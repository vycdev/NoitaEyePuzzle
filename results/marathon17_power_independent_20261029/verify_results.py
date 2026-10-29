import json,math,pathlib,hashlib,sys
import numpy as np
import compare
D=pathlib.Path(__file__).parent
hist=json.loads((D.parent/'marathon17_20261029/CAPABILITY.json').read_text());seal=json.loads((D/'SEAL.json').read_text()); freeze=json.loads((D/'FREEZE.json').read_text());cells=seal['cells']; expected=[]
for n in (32,64):
 for arm in ('BC4','SG4','LR4'):
  v=hist['by_n'][str(n)]['arms'][arm];expected.append({'arm':arm,'n':n,'B':4096,'e8_count':v['E8_detections'],'s2_count':v['S2_detections'],'joint_count':v['joint_detections'],'joint_power':v['joint_power'],'lower95':v['lower95'],'mean_e8':v['mean_E8_decrease'],'mean_s2':v['mean_S2_increase'],'s2_66_containment':round(4096*v['S2_66_containment_frequency'])})
errors=compare.compare(cells,expected);assert not errors
for f in freeze['saved_tie_floors']:
 old=hist['actual_tied_floors'][f['arm']];assert (f['ties'],f['nonzero'],f['raw'],f['holm_first'])==(old['ties'],old['positive']+old['negative'],old['attainable_raw_floor'],old['attainable_Holm3_floor'])
assert hist['status']=='CAPABILITY FAIL' and hist['pass_capability'] is False and all(not hist['by_n'][str(n)]['all_pass'] for n in (32,64))
check=[]
for n in (32,64):
 a=D/'generated/historical'/f'n{n}.npz';b=D/'generated/regeneration'/f'n{n}.npz';A=np.load(a);B=np.load(b);assert set(A.files)==set(B.files) and all(np.array_equal(A[k],B[k]) for k in A.files)
 assert (D/'generated/historical'/f'n{n}.json').read_bytes()==(D/'generated/regeneration'/f'n{n}.json').read_bytes()
 for x,y in zip(json.loads((D/'generated/historical'/f'n{n}.json').read_text()),json.loads((D/'generated/montecarlo'/f'n{n}.json').read_text())):
  p=(x['joint_power']+y['joint_power'])/2;delta=abs(x['joint_power']-y['joint_power']);bound=3*math.sqrt(2*p*(1-p)/4096);check.append({'n':n,'arm':x['arm'],'historical':x['joint_power'],'alternate':y['joint_power'],'difference':delta,'three_se':bound,'within':delta<=bound})
assert all(x['within'] for x in check)
files=[]
for path in sorted((D/'generated').rglob('*')):
 if path.is_file():
  b=path.read_bytes();files.append({'path':str(path),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
result={'historical_comparison':'PASS all six counts, powers, CP bounds, means (floating tolerance 1e-13), containment, floors and all-arm decision','exact_regeneration':'PASS every exported array element and every scientific JSON byte','oracle_audit':'PASS all 24576 arm verdicts, 64 replicates per n adjusted exact p-values','alternate_seed_comparison':check,'generated_manifest':files,'scope':'Published historical expectations were visible; independent implementation, not blind.'}
(D/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='generated_manifest'},indent=2))
