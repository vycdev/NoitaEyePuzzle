#!/usr/bin/env python3
import json,pathlib,time
import pipeline as p
import evaluate
start=time.monotonic();p.pin();ps=p.load_packets(8);pred=[p.predict(x) for x in ps];packets=[];scores=[]
for source,x in zip(ps,pred):
 out=p.physical(source['key'],source['pt']);c,o,b,c6=p.physical_summary(out,pt=source['pt']);packet=dict(source,S=out);score={k:source[k] for k in ('id','trial','language','book')};score.update(lag_counts=c,opportunities=o,b_fraction=b,C6_fraction=c6);packets.append(packet);scores.append(score)
base=p.G/'pilot_complete';base.mkdir(exist_ok=True)
for name,obj in [('predictions',pred),('packets',packets),('scores',scores)]:p.dump(base/(name+'.json'),obj)
def run(dest):
 dest.mkdir(exist_ok=True);objs=[json.loads((base/(name+'.json')).read_text()) for name in ('predictions','packets','scores')];report,actual=evaluate.evaluate(*objs);p.dump(dest/'validation.json',report);p.dump(dest/'physical.json',actual);p.dump(dest/'summary.json',p.aggregate(objs[0]));return report
r=run(base/'run1');r2=run(base/'run2');assert not r['discrepancies'] and r['doubles']==0
for f in ('validation.json','physical.json','summary.json'):assert (base/'run1'/f).read_bytes()==(base/'run2'/f).read_bytes()
faults={}
for kind in ('missing','duplicate','denominator','count','semantic'):
 s=json.loads((base/'scores.json').read_text())
 if kind=='missing':s.pop()
 elif kind=='duplicate':s[-1]=s[0]
 elif kind=='denominator':s[0]['b_fraction'][1]+=1
 elif kind=='count':s[0]['lag_counts'][0]+=1
 else:s[0]['C6_fraction'][0]+=1
 p.dump(base/'corrupt.json',s);s=json.loads((base/'corrupt.json').read_text());_=p.sha(base/'corrupt.json')
 try:faults[kind]=bool(evaluate.evaluate(pred,packets,s)[0]['discrepancies'])
 except AssertionError:faults[kind]=True
assert all(faults.values());result={'summary':r,'faults':faults,'seconds':round(time.monotonic()-start,3),'regeneration':'byte identical'};p.dump(base/'receipt.json',result);print(json.dumps(result))
