#!/usr/bin/env python3
import datetime,hashlib,json,math,random,time
from pathlib import Path
import main583 as m
from counter583 import count
P=m.P;G=m.G; cfg=json.loads((P/'CONTINUATION_FREEZE.json').read_text()); m.clock('continuation controls begin');rng=random.Random(json.loads((P/'CONTINUATION_FIX_FREEZE.json').read_text())['seed']); packets=[];rows=[];t=time.monotonic()
for z in range(cfg['packets']):
 for attempt in range(1,10001):
  labels=rng.sample(range(83),42); available=[x for x in range(83) if x not in labels]; b=[]
  for size in m.L:
   pool=rng.sample(available,5);a=[rng.choice(pool)]
   for i in range(1,size):a.append(rng.choice([x for x in pool if x!=a[-1]]))
   b.append(a)
  aa=labels[:21]+labels[:3];bb=labels[21:]+labels[21:24];b[0][30:54]=aa;b[1][30:54]=bb; neg=[x[:] for x in b];neg[1][53]=labels[24]
  if all(all(s[i]!=s[i-1] for i in range(1,len(s))) for pack in (b,neg) for s in pack):break
 else:raise RuntimeError('packet construction cap exceeded')
 pos=count(b,24,m.cuts,m.protect);n=count(neg,24,m.cuts,m.protect);
 if pos['conditioned_positions']<=n['conditioned_positions']:
  m.save(P/'CONTINUATION_CONTROL_FAILURE.json',{'id':z,'attempt':attempt,'positive':m.slim(pos),'negative':m.slim(n),'positive_bodies':b,'negative_bodies':neg,'reason':'overlapping windows leave no endpoint-union gain'});raise AssertionError('planted gain absent')
 packets.append({'id':z,'positive':b,'negative':neg});rows.append({'id':z,'attempts':attempt,'positive':m.slim(pos),'negative':m.slim(n),'gain':pos['conditioned_positions']-n['conditioned_positions']})
 if z<2:
  assert pos==count(b,24,m.cuts,m.protect,slow=True);assert n==count(neg,24,m.cuts,m.protect,slow=True)
hits=0
for _ in range(1000):
 a=[rows[rng.randrange(16)]['gain'] for _ in range(64)];win=sum(x>0 for x in a);loss=sum(x<0 for x in a);n=win+loss;p=sum(math.comb(n,k) for k in range(win,n+1))/2**n if n else 1;hits+=p<.05
power=hits/1000;assert power>=.8
path=G/'continuation_controls_packets.json';m.save(path,packets);data=path.read_bytes();m.save(P/'CONTINUATION_CONTROLS.json',{'status':'PASS','pre_eye':False,'pairs':rows,'whole_packet_resamples':1000,'sample_size':64,'alpha':.05,'rejections':hits,'power':power,'direct_oracle_pairs':2,'packet_bytes':len(data),'packet_sha256':hashlib.sha256(data).hexdigest(),'max_attempts':max(x['attempts'] for x in rows),'elapsed_seconds':time.monotonic()-t,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});m.clock('continuation controls complete');print('full controls pass',power,'max attempts',max(x['attempts'] for x in rows),flush=True)
