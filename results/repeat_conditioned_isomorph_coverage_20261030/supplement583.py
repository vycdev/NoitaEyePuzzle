import json,random,math,datetime
from pathlib import Path
import main583 as m
from counter583 import count
r=random.Random(583000002); pairs=[]
for z in range(16):
 b=[[r.randrange(83) for _ in range(n)] for n in m.L];labels=r.sample(range(83),42);a=labels[:21]+labels[:3];v=labels[21:]+labels[21:24];b[0][30:54]=a;b[1][30:54]=v
 neg=[x[:] for x in b];neg[1][53]=labels[24];p=count(b,24,m.cuts,m.protect);n=count(neg,24,m.cuts,m.protect);pairs.append({'positive':p['conditioned_positions'],'negative':n['conditioned_positions'],'gain':p['conditioned_positions']-n['conditioned_positions']})
hits=0
for z in range(1000):
 q=[pairs[r.randrange(16)]['gain'] for _ in range(64)];wins=sum(x>0 for x in q);losses=sum(x<0 for x in q);n=wins+losses;p=sum(math.comb(n,k) for k in range(wins,n+1))/2**n if n else 1;hits+=p<.05
out={'stage':'supplement after Eye; cannot repair forward ordering','pairs':pairs,'positive_gains':sum(x['gain']>0 for x in pairs),'power':hits/1000,'n':64,'resamples':1000,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};m.save(m.P/'SUPPLEMENT.json',out);print(out,flush=True);m.clock('supplement checkpoint')
