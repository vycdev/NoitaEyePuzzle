import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from legality758 import *
from stage1_758 import SPECS,classify
clock('legality_adapter_before');r=[]
# Exercise the exact path-cut search independently on a literal three-position graph.
sites=[(0,1,25),(0,2,25)];H=[dict(i=1,j=0,start=25,other_start=26,length=1),dict(i=2,j=0,start=25,other_start=27,length=1)]
z=minimum_remove(sites,H,'triples');assert z['minimum']==1
z=minimum_remove(sites,H,'near');assert z['minimum']==2
# Saved blocks test renderer/reducer inputs without Eye feature evaluation.
for path in [Q/'generated/main/packets.jsonl',O/'generated/main/packets.jsonl',M/'generated/menu/packets.jsonl']:
 p=next(p for p in stream(path)if not p['control']);ss=raw_sites(p['S'])
 for mode in('triples','near'):r.append(dict(path=str(path.relative_to(ROOT)),mode=mode,result=minimum_remove(ss,p['H'],mode)))
save('LEGALITY_ADAPTER_CONTROL.json',dict(status='PASS',literal_minimum_triples=1,literal_minimum_near=2,saved=r))
