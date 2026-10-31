print('DIAGNOSE761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
a=load(P/'TRANSFER_ARITHMETIC.json');b=load(G/'standalone_replay/TRANSFER_ARITHMETIC.json');diff=[]
def walk(x,y,path=''):
 if isinstance(x,dict)and isinstance(y,dict):
  for k in x.keys()|y.keys():
   if k not in x or k not in y:diff.append((path+'/'+str(k),'KEY'))
   else:walk(x[k],y[k],path+'/'+str(k))
 elif isinstance(x,list)and isinstance(y,list):
  if len(x)!=len(y):diff.append((path,'LENGTH'))
  for i,(u,v)in enumerate(zip(x,y)):walk(u,v,path+'/'+str(i))
 elif x!=y:diff.append((path,x,y))
walk(a,b);print(json.dumps(dict(diffs=len(diff),first=diff[:30])),flush=True)
