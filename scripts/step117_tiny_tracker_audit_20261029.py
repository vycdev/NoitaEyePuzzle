import json,hashlib,datetime,itertools
from pathlib import Path
R=Path('results/tiny_tracker_solver_20261029');G=R/'generated'
def reference(k,text,decode=False):
 n,s,h,L=k['n'],k['s'],k['h'],k['L']; pv=None; voices=[(n[0],0,1),(n[1],1,1)];result=[]
 for t,value in enumerate(text):
  rank=[]
  for x in range(7):
   score=0
   for note,age,amplitude in voices:
    distance=min((x-note)%7,(note-x)%7);score+=(amplitude+1)*(3-distance)
   rank.append((-score,x))
  rank.sort(); labels=[L[(x+h)%7] for _,x in rank if L[(x+h)%7]!=pv]
  if decode:
   if value not in labels[:3]:return result,False
   a=labels.index(value);result.append(a);y=value
  else:a=value;y=labels[a];result.append(y)
  pv=y;voices=[(p,d+1,b) for p,d,b in voices]
  i=(0 if voices[0][1]>=voices[1][1] else 1) if a==2 else t%2
  voices[i]=(n[a],0,0 if a==2 else 1+a);h=(h+s[a])%7
 return result,True
out={}
for stage in ['PILOT','MAIN']:
 plants=json.loads((G/(stage+'_answers.json')).read_text()); rows=json.loads((R/(stage+'_SEALED.json')).read_text()); summary=[]
 for z,w in zip(plants,rows):
  item={'id':z['id'],'null':w['null']['status']}
  if w['plant']['status']=='SAT':
   k=w['plant']['key'];true=z['key'];item['replay']=all(reference(k,p)[0]==c for p,c in zip(z['pt'],z['ct']));item['planted_replay']=all(reference(true,p)[0]==c for p,c in zip(z['pt'],z['ct']))
   correct=0;valid=0
   for p,h,c in zip(z['pt'],z['held'],z['ct']):
    full=reference(true,p+h)[0];pred,ok=reference(k,full,True); valid+=ok
    correct+=sum(a==b for a,b in zip(pred[len(p):],h))
   item.update(held_plaintext_correct=correct,held_total=576,valid_continuations=valid,exact=correct==576 and valid==9,true_key=k==true)
   # Constant-phase coordinate gauge; verify explicitly, including any unexplained differences.
   shifts=[d for d in range(7) if k['n']==true['n'] and k['s']==true['s'] and k['h']==(true['h']+d)%7 and all(k['L'][(x+d)%7]==true['L'][x] for x in range(7))]
   item['phase_gauge_shifts']=shifts
   if not shifts:
    # Test finite reset words up to length 8, report first differing prediction.
    witness=None
    for length in range(1,9):
     for t in itertools.product(range(3),repeat=length):
      a=reference(true,t)[0];b=reference(k,t)[0]
      if a!=b:witness={'text':t,'planted_cipher':a,'witness_cipher':b};break
     if witness:break
    item['different_prediction']=witness
  summary.append(item)
 out[stage]=summary
(R/'INDEPENDENT_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
