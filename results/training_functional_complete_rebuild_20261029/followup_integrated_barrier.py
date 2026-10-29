"""Exercise real packet validation through the real file finalizer."""
import tempfile,json,hashlib,copy
from pathlib import Path
from finalizer import finish
from validators import verify_packet

def evaluate(x):
 return verify_packet(x['n'],set(x['I']),[[tuple(u) for u in c] for c in x['choices']],tuple(x['readers']),[tuple(u) for u in x['actions']],{int(k):None if v is None else tuple(v) for k,v in x['parents'].items()},x['count'],tuple(x['deck']),x['words'],[(tuple(d),[tuple(u) for u in a]) for d,a in x['menu']])

def main():
 u=[1,2,0];d=[0,1,2];g={'n':3,'I':[0,1,2],'choices':[[u]],'readers':[0],'actions':[u],'parents':{'0':None,'1':[0,0],'2':[1,0]},'count':1,'deck':d,'words':[[0,0]],'menu':[[d,[u]]]}
 with tempfile.TemporaryDirectory(dir='results/training_functional_complete_rebuild_20261029/generated') as td:
  f=Path(td)/'fixture.json'
  def test(v,expected):
   b=json.dumps(v).encode();f.write_bytes(b);h=hashlib.sha256(b).hexdigest();assert finish(f,h,evaluate)==expected
  test(g,'PASS')
  bad=copy.deepcopy(g);bad['parents']['0']=[2,0];test(bad,'DISCREPANCY')
  bad=copy.deepcopy(g);bad['parents']['1']=[2,0];test(bad,'DISCREPANCY')
  bad=copy.deepcopy(g);bad['parents']={'0':None};test(bad,'UNKNOWN')
  bad=copy.deepcopy(g);bad['parents']={'1':None};test(bad,'DISCREPANCY')
  bad=copy.deepcopy(g);bad['choices'][0].append(u);test(bad,'DISCREPANCY')
  bad=copy.deepcopy(g);bad['count']=2;test(bad,'DISCREPANCY')
  bad=copy.deepcopy(g);bad['menu'][0][1]=[[0,1,2]];test(bad,'DISCREPANCY')
  raw=b'{"broken":';f.write_bytes(raw);assert finish(f,hashlib.sha256(raw).hexdigest(),evaluate)=='BLOCKED_INPUT'
  f.write_bytes(b'{}');assert finish(f,'0'*64,evaluate)=='BLOCKED_INPUT'
  f.unlink();assert finish(f,'0'*64,evaluate)=='BLOCKED_INPUT'
 print('PASS: real packet verifier through file finalizer, PASS/UNKNOWN/DISCREPANCY/BLOCKED_INPUT and corrupt/missing fixtures')
if __name__=='__main__':main()
