print('STEP873 CONTROLS ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import decode,recount_all
from study873 import ownrows,jsonlines
from stats873 import *
def check_pins():
 p=read(D/'PROTOCOL.json');issues=[]
 for name,expected in p['code_pins'].items():
  if sha(D/name)!=expected:issues.append('frozen code edited:'+name)
 for x in p['eye_inputs']:
  if sha(x['path'])!=x['sha256']:issues.append('frozen input edited:'+x['path'])
 return issues
def audit(packet,row,cal,test,eye,bank=None):
 issues=[]
 try:
  assert lawful(packet['key']),'planted unlawful encoder key'
  assert decode(packet['ct'],packet['key'])==packet['source']['pt'],'decoder mismatch'
  z=recount_all(packet['ct'])
  for name in z:
   if name=='windows':assert sorted(z[name])==sorted(row[name]),name
   else:assert canon(z[name])==canon(row[name]),name
 except (AssertionError,ValueError,KeyError) as e:issues.append('packet observer:'+str(e))
 try:audit_reference(cal,test,'I_ARC')
 except AssertionError as e:issues.append(str(e))
 if hashlib.sha256(canon(eye).encode()).hexdigest()!=read(D/'PROTOCOL.json')['eye_pooled_hash']:issues.append('Eye gaps edited after freeze')
 if bank is not None and not lawful(bank):issues.append('non-lawful bound bank')
 return issues
def final_path(issues,incomplete=False,power=None,placements=None):
 label=final_label(not issues,incomplete,dict(T_max=1,T_maha=1) if power is None else power,False,False,placements or {c:dict(T_max=.5,T_maha=.5) for c in ['unconditional','LATE5']})
 # Serialize the actual report result, then read the rendered result back.
 out=dict(label=label,issues=issues);return json.loads(canon(out))
def run():
 clock('statistics_freeze_before');protocol();clock('statistics_freeze_complete',protocol_sha=sha(D/'PROTOCOL.json'))
 clock('controls_before');rr=ownrows('rebuild');cal,test=split_rows(rr);eye=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled']
 packet=next(jsonlines(G/'rebuild/packets0.jsonl'));row=next(r for r in rr if r['trial']==packet['trial'])
 baseline=audit(packet,row,cal,test,eye);assert not baseline,baseline
 out=[]
 def save(name,issues):
  z=final_path(issues);assert z['label']=='FAILED_CONTROL',(name,z);out.append(dict(control=name,**z))
 r=copy.deepcopy(row);r['gaps']=r['gaps'][1:]+[r['gaps'][0]];save('gap off by one',audit(packet,r,cal,test,eye))
 for part in range(2):
  found=False
  for p in jsonlines(G/'rebuild'/f'packets{part}.jsonl'):
   r=next(z for z in rr if z['trial']==p['trial'])
   if r['closures']>69:
    altered=copy.deepcopy(r);altered['closures']=69;save('capped closure counter',audit(p,altered,cal,test,eye));found=True;break
  if found:break
 edited=copy.deepcopy(eye);edited['2']+=1;save('Eye gaps edited after freeze',audit(packet,row,cal,test,edited))
 save('overlapping halves',audit(packet,row,cal,test+[cal[0]],eye))
 wrong=copy.deepcopy(cal);wrong[0]['family']='K0P';save('wrong machine reference',audit(packet,row,wrong,test,eye))
 mutant=copy.deepcopy(packet);k=mutant['key'];x=k['B'][0];y=next(t for t in range(k['n']) if t not in k['B']);k['P'][0][x],k['P'][0][y]=k['P'][0][y],k['P'][0][x];mutant['ct']=encode(mutant['source']['pt'],k)
 mutated_row=metrics(mutant['ct']);save('planted encoder law violation',audit(mutant,mutated_row,cal,test,eye))
 bank=dict(n=5,A=2,depth=3,B=[0,1],P=[list(range(5))]*2,D=list(range(5)),start=0)
 save('non-lawful bank in bound checker',audit(packet,row,cal,test,eye,bank))
 assert not check_pins(),check_pins()
 write(D/'CONTROLS.json',dict(passed=True,baseline=final_path(baseline),controls=out,all_reached_real_label=True));clock('controls_complete',controls=len(out))
if __name__=='__main__':run()
