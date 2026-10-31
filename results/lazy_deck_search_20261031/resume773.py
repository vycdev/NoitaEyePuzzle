print('773_RESUME_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
r=read('REPAIRS.json');r.append(dict(kind='no_value',number=2,values_unchanged=True,description='Landscape plant diagnostic used search node cap20000 and asserted its lower bound was full. The pre-cohort plant diagnostic already proved full at cap10000000. Use that diagnostic cap only for the unused baseline assertion, retain all36 completed rows byte-identically, and resume the remaining tags. Every scored landscape/search evaluation keeps cap20000.'));save('REPAIRS.json',r)
clock('stage1_resume_checkpoint')
# Inspect exactly one saved K0 record's schema before its later streaming run.
B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')
with B.open() as f:
 for line in f:
  x=json.loads(line)
  if x.get('id')=='K0_W1' and x.get('index')==0:
   save('FULL_SIZE_SCHEMA.json',dict(block_keys=sorted(x),key_keys=sorted(x['key']),m=len(x['key'].get('pairs',x['key'].get('swaps',[[]]))[0]),A=len(x['key']['read']),field_sizes={k:len(v) for k,v in x['key'].items() if isinstance(v,list)}));print(read('FULL_SIZE_SCHEMA.json'),flush=True);break
