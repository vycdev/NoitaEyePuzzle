print('786_H83_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import trial_for
import cipher786 as C,random

def run():
 clock('stage2_H83_before');jobs=[dict(trial=trial_for(786040000,i),index=i,sources=[dict(id='WP83',law='BASELINE',V=83)]) for i in range(128)];path=node('accepted',jobs,'h83_sources');count=[];proof=[]
 with (G/'h83_packets.jsonl').open('w') as f:
  for obj in rows(path):
   rng=random.Random(int(digest([786000000,'H83',obj['trial']]),16));deck=list(range(83));rng.shuffle(deck);S=[(i+1)%83 for i in range(83)];U=[]
   for j in range(83):
    order=list(range(83));rng.shuffle(order);T=list(range(83))
    for x,y in zip(order[:16:2],order[1:16:2]):T[x],T[y]=T[y],T[x]
    U.append([S[p] for p in T])
   k=dict(kind='H83',d=0,read=list(range(83)),deck=deck,S=S,actions=U);s=obj['sources']['WP83'];q=C.packet(s,k,'H83',obj['trial'],obj['index'],'H83_report_only');d=sum(x==y for ct in q['S'] for x,y in zip(ct,ct[1:]));count.append(dict(trial=q['trial'],language=q['language'],doubles=d));f.write(canon(q)+'\n')
 save('H83_DOUBLES.json',dict(status='DONE',weight=0,law='No hole means no conditioned hole swap. Uniform8-disjoint-swap action per83 units, fixed S cycle, random deck; no legality rejection. Only doubles read.',trials=128,pairs=128*1018,doubles=sum(r['doubles'] for r in count),zero_double_blocks=sum(r['doubles']==0 for r in count),iid_flat_expected=128*1018/83,rows=count));checkpoint('stage2_H83',status='DONE',doubles=sum(r['doubles'] for r in count))
if __name__=='__main__':run()
