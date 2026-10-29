"""Post-seal diagnostic; does not change the frozen report or restart searches."""
import json
from pipeline290 import *
clock('diagnostic_before')
oracle=history();tag=297100000;null=297110000
p,ct,answer=oracle.make_case(7,4,tag); packet={'tag':tag,'params':p,'ciphertext':ct};disk=read(f'generated/solver/{tag}.input.json');a=read(f'generated/evaluator/{tag}.answer.json')
def diff(x,y,path='$'):
 if type(x)!=type(y):
  if isinstance(x,(list,tuple)) and isinstance(y,(list,tuple)) and len(x)==len(y): return [(path,type(x).__name__,type(y).__name__)]+sum((diff(i,j,path+'['+str(k)+']') for k,(i,j) in enumerate(zip(x,y))),[])
  return [(path,type(x).__name__,type(y).__name__)]
 if isinstance(x,dict):
  if set(x)!=set(y):return [(path,'keys','keys differ')]
  return sum((diff(x[k],y[k],path+'.'+str(k)) for k in x),[])
 if isinstance(x,(list,tuple)):
  if len(x)!=len(y):return [(path,'length','length differs')]
  return sum((diff(i,j,path+'['+str(k)+']') for k,(i,j) in enumerate(zip(x,y))),[])
 return [] if x==y else [(path,repr(x),repr(y))]
normalize=lambda x:json.loads(json.dumps(x,allow_nan=False))
d=diff(packet,disk);ad=diff(answer,a)
assert normalize(packet)==disk and normalize(answer)==a
assert read(f'generated/solver/{null}.input.json')==null_for(disk,null)
verify_seal('PILOT297_INPUT_SEAL.json');verify_seal('PILOT297_OUTPUT_SEAL.json')
rows=read('generated/PILOT297_ROWS.json')['rows'];verify_rows(rows,[tag],[null]);replay_science(rows,[tag],[null])
save('PILOT_DIAGNOSTIC.json',{'input_differences':d,'answer_differences':ad,'json_value_seed_replay':True,'null_seed_replay':True,'sealed_stream_replay':True,'frozen_report_still_fails':True,'checkpoint':clock('diagnostic_after')})
