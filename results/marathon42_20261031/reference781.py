"""759 instrument sources, with prefix tree supplied by a saved synthetic TB3 object.

This adapter suppresses759's extra Eye INPUT read. Scientific functions remain
byte-pinned; only their input binding and task output/native paths are replaced.
"""
from common781 import *
import ast,types,sys
MODULE=None
def init():
 global MODULE
 if MODULE is not None:return MODULE
 from cipher781 import init as ci
 ci()
 import cipher781
 P=cipher781.P759;P.G=G;P.D=D;P.save=save;P.clock=clock
 # source759 imports this already-initialized safe definition module.
 old=sys.modules.get('run759');sys.modules['run759']=P
 try:
  path=ROOT/'results/map_corner_redteam_20261031/source759.py';tree=ast.parse(path.read_text());tree.body=[n for n in tree.body if not(isinstance(n,ast.Assign) and any(isinstance(t,ast.Tuple) and any(isinstance(x,ast.Name) and x.id=='MAP' for x in t.elts) for t in n.targets))]
  m=types.ModuleType('source759_781');m.__file__=str(D/'source759_781.py');q=next(q for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl') if q['id']=='K0');pt=q['pt'];m.TREE=[(i,j,next(t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b)) for i,j in itertools.combinations(range(9),2)];m.MAP=[]
  for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
   p=[OFF[x['body']]+x['position'] for x in group];m.MAP.extend((p[0],x) for x in p[1:])
  exec(compile(tree,str(path),'exec'),m.__dict__);m.G=G;m.D=D;m.NATIVE=None;m.save=save;MODULE=m
 finally:
  if old is None:sys.modules.pop('run759',None)
  else:sys.modules['run759']=old
 return MODULE
def make(trial,index,w):
 m=init();s=m.generate(trial,index,w);s['law']=f'REFERENCE_W{w}';return s
