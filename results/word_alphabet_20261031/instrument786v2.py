print('786_INSTRUMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import trial_for
import cipher786 as C,reduce786 as V,ast

def source_module():
 C.init();P=C.P759;old=sys.modules.get('run759');sys.modules['run759']=P
 try:
  path=ROOT/'results/map_corner_redteam_20261031/source759.py';tree=ast.parse(path.read_text());tree.body=[n for n in tree.body if not(isinstance(n,ast.Assign) and any(isinstance(t,ast.Tuple) and any(isinstance(x,ast.Name) and x.id=='MAP' for x in t.elts) for t in n.targets))]
  m=types.ModuleType('source759_786');m.__file__=str(D/'source759_786.py');m.MAP=[]
  for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
   p=[OFF[x['body']]+x['position'] for x in group];m.MAP.extend((p[0],x) for x in p[1:])
  prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];m.TREE=[(i,j,prefix[k]) for k,(i,j) in enumerate(itertools.combinations(range(9),2))];exec(compile(tree,str(path),'exec'),m.__dict__)
  b=read(G/'books.jsonl')['books'];m.books=lambda:b;m.G=G;m.NATIVE=None;m.D=D;return m
 finally:
  if old is None:sys.modules.pop('run759',None)
  else:sys.modules['run759']=old

def run():
 clock('stage3_instrument_before');m=source_module();booklist=m.books();jobs=[]
 for i in range(256):
  b=m.book_for(i);jobs.append(dict(trial=trial_for(906000000,i),index=i,alphabets=[len(b['alphabet'])]))
 kp=node('keys',jobs,'instrument_keys');rr=[];count=0
 with (G/'instrument_packets.jsonl').open('w') as pf,(G/'instrument_rows.jsonl').open('w') as rf:
  for obj in rows(kp):
   i=obj['index'];b=m.book_for(i);A=len(b['alphabet'])
   for id,w,machine in [('K0_W1',1,'K0'),('R63_W2',2,'R_6_3')]:
    s=m.generate(obj['trial'],i,w);s['law']='REFERENCE_W'+str(w);s['A']=A;k=obj['keys'][str(A)][machine];q=C.packet(s,k,id,obj['trial'],i,'instrument');r,H=V.measured(q);r['bin1pass']=r['bins'][0]<=6;rr.append(r);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n')
   count+=1
   if count%32==0:clock('stage3_instrument_chunk',trials=count)
 a=[r for r in rr if r['id']=='K0_W1'];b=[r for r in rr if r['id']=='R63_W2'];run=V.pair(a,b,'RUN5');bin1=V.pair(b,a,'bin1pass');passed=run['p']<.01 and bin1['p']<.01;save('INSTRUMENT.json',dict(n=256,RUN5=run,bin1=bin1,passed=passed,source='759 unchanged order3 equality-conditioned W1/W2, allowed receipt map and published prefix only; not a study arm.'));s=state();s['instrument']=passed;seal(s);checkpoint('stage3_instrument',status='DONE',passed=passed)
if __name__=='__main__':run()
