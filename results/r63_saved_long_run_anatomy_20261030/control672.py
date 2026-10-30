import anatomy672 as a
import json,random,time,collections,pathlib
G=a.G

def consume(path, control=True, budget=True, expected=None):
 if not control:return {'status':'FAIL'}
 if not budget:return {'status':'UNPOWERED_RUNTIME'}
 if not path.exists():return {'status':'MISSING'}
 data=json.loads(path.read_text());counts=collections.Counter();carriers=set()
 for p in data:
  assert len(p['S'])==9
  xs=a.intervals(p,a.scan_loop);ys=a.intervals(p,a.scan_boolean)
  if xs!=ys:return {'status':'DISCREPANCY'}
  for x in xs:
   if x['length']>=13:counts[x['arm']]+=1;carriers.add((x['trial'],x['arm']))
 if expected is not None and (len(carriers),sum(counts.values()))!=expected:return {'status':'DISCREPANCY'}
 return {'status':'PASS' if data else 'EMPTY','carriers':len(carriers),'intervals':sum(counts.values())}

def run():
 rng=random.Random(672);bad=collections.Counter();equation=0;post=0;match=0
 # Delayed and guarded LF machines with deliberately noncommuting permutations.
 for kind in ('RAIL','LF4'):
  for repetition in range(150):
   n=9;A=4
   def perm():
    z=list(range(n));rng.shuffle(z);return z
   k=dict(deck=perm(),read=[0,2,4,6],d=2 if kind=='RAIL' else 0,kind=kind,guard=kind=='LF4',spare=8,S=perm(),actions=[perm() for _ in range(A)])
   x=[rng.randrange(A) for _ in range(35)];y=[rng.randrange(A) for _ in range(35)]
   t=a.engine(k,x);u=a.engine(k,y);assert t==a.engine(k,x,True) and u==a.engine(k,y,True)
   for fault in ('composition','immediate','history','guard'):
    bad[fault]+=sum(v['output']!=w['output'] for v,w in zip(t,a.engine(k,x,mutant=fault)))
   for i,(v,w) in enumerate(zip(t,u)):
    inv=[0]*n
    for site,label in enumerate(v['deck']):inv[label]=site
    R=[inv[z] for z in w['deck']]; actual=v['output']==w['output'];assert (R[w['effective']]==v['effective'])==actual;equation+=1
    wrong=[0]*n
    for site,label in enumerate(w['deck']):wrong[label]=site
    reverse=[wrong[z] for z in v['deck']]
    if (reverse[w['effective']]==v['effective'])!=actual:bad['wrong_inverse']+=1
    if i+1<len(t):
     invnext=[0]*n
     for site,label in enumerate(t[i+1]['deck']):invnext[label]=site
     if (invnext[u[i+1]['deck'][w['effective']]]==v['effective'])!=actual:post+=1
    if actual and v['effective']!=w['effective']:match+=1
 assert all(bad[x]>0 for x in ('composition','immediate','history','guard','wrong_inverse')) and post>0 and match>0
 # Coherent legal physical return: find an actual repeated-output interval from a tiny machine.
 k=dict(deck=list(range(9)),read=[0,2,4,6],d=1,kind='RAIL',guard=False,spare=8,S=list(range(9)),actions=[list(range(9)) for _ in range(4)])
 s1=[0,1]+[2]*14+[3]*5;s2=[0,3]+[2]*14+[0]*5
 c1=[z['output'] for z in a.engine(k,s1)];c2=[z['output'] for z in a.engine(k,s2)]
 p={'trial':9,'id':'X','language':'en','book':'toy','key':k,'pt':[s1,s2]+[s1]*7,'S':[c1,c2]+[c1]*7};runs=a.intervals(p,a.scan_loop);r=next(z for z in runs if z['pair']==[0,1] and z['length']==13);t=a.trace(p,r);assert all(z['return_identity'] for z in t['ticks'][1:-1]);assert a.intervals(p,a.scan_boolean)==runs
 # Actual serialised consumer with full carrier count, a late-position event and a multi-pair carrier.
 empty=G/'control_empty.json';empty.write_text('[]');assert consume(empty)['status']=='EMPTY'; assert consume(G/'absent')['status']=='MISSING';assert consume(empty,control=False)['status']=='FAIL';assert consume(empty,budget=False)['status']=='UNPOWERED_RUNTIME';assert consume(empty,expected=(1,1))['status']=='DISCREPANCY'
 baseline={'trial':0,'id':'X','language':'en','book':'toy','S':[[0]*20 for _ in range(9)]}; dataset=[{**baseline,'trial':i} for i in range(16384)];dataset[-1]=dict(trial=16383,id='X',language='en',book='toy',S=[[0]*30 for _ in range(8)]+[[0,1,1]+[0]*13+[1]*14]); path=G/'control_full.json';path.write_text(json.dumps(dataset));st=time.monotonic();out=consume(path,expected=(1,8));assert out['status']=='PASS';assert consume(path,expected=(8,8))['status']=='DISCREPANCY'
 return {'status':'PASS','tiny_mutant_emission_mismatches':dict(bad),'wrong_post_emission_timing_mismatches':post,'identity_checks':equation,'equal_output_different_sites':match,'coherent_planted_run':r,'serialized_carriers':16384,'expected_qualifying_carriers':1,'expected_intervals':8,'full_consumer_seconds':time.monotonic()-st,'branches':['EMPTY','MISSING','FAIL','UNPOWERED_RUNTIME','DISCREPANCY','PASS'],'limitations':'The original census is exposed by the historical study.'}
if __name__=='__main__':
 a.stamp('extended_controls_start');r=run();a.save(a.D/'EXTENDED_CONTROLS.json',r);a.stamp('extended_controls_end');print(json.dumps(r))
