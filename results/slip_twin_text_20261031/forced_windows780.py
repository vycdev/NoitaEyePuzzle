print('780_FORCED_WINDOWS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_forced_windows_before');out={}
for kind in ['SB3L','W1L','F1L','BX']:
 p=plan780(kind,3 if kind in ['SB3L','BX']else 0);ids=[p['ids'][o:o+n]for o,n in zip(OFF,L)]
 for settle in [0,3]:
  wins=[]
  for i,j in itertools.combinations(range(9),2):
   for delta in range(24-L[i],L[j]-23):
    lo=max(0,-delta);hi=min(L[i],L[j]-delta);start=None
    for t in range(lo,hi+1):
     eq=t<hi and ids[i][t]==ids[j][t+delta]
     if eq and start is None:start=t
     if not eq and start is not None:
      if t-start-settle>=24:wins.append(dict(i=i,j=j,offset=delta,start=start+settle,end=t,distinct_root_ids=len(set(ids[i][start+settle:t]))))
      start=None
  u=R.UF()
  for w in wins:
   for t in range(w['start'],w['end']):u.union(OFF[w['i']]+t,OFF[w['j']]+t+w['offset'])
  ss=sorted(len(g)for g in u.components()if len(g)>1);out[kind+'/'+str(settle)]=dict(windows=wins,R=sum(ss),J=len(ss),M=len(wins),largest=max(ss,default=1),histogram=dict(collections.Counter(ss)),above7=max(ss,default=1)>7,scope='Every forced literal-equal span from the complete opening/map/site root graph, after settling. Includes openings; no incidental equality from alphabet-name collisions or unforced isomorphs. Root richness is an upper bound on actual letter richness, so these are geometric guaranteed-copy candidates rather than an assertion every window passes richness.')
save('FORCED_WINDOW_CLOSURE.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,all_forced_literal_spans=True,cells=out,new_ciphers=0));print(canon({k:{f:v[f]for f in ['R','J','M','largest','above7']}for k,v in out.items()}),flush=True);checkpoint('late_forced_windows',passed=True)
