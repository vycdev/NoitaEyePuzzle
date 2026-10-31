print('771_OBJECT_REPLAY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common771 import *
from source771 import guarded_source
def run():
 native();start=time.monotonic();targets=load(P/'OBJECT_REPLAY.json')['objects'];out=[]
 with Node()as node:
  for t in targets:
   assert time.monotonic()-start<600,'replay cap';law,m=t['id'].split('__');s=guarded_source(node,law,t['trial'],t['index']);source_check(s);assert independent_plain(s['pt'])['largest']<=5;k=node.call(dict(mode='keys',A=s['A'],trial=t['trial']))[m];q=W.packet(s,k,t['id'],'main');r=measured(q);assert digest(q)==t['object_hash']and digest(r)==t['row_hash'];out.append(dict(trial=t['trial'],id=t['id'],object_hash=digest(q),row_hash=digest(r)))
 save('REPLAY_VERIFICATION.json',dict(status='PASS',objects=len(out),trials=len({x['trial']for x in out}),seconds=time.monotonic()-start,records=out))
if __name__=='__main__':run()
