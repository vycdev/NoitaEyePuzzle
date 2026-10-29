import json,sys,time,hashlib
from pathlib import Path
from selector import hits,graph,bfs,cuts
from estimator import fit,predict,grid
from fractions import Fraction as F
from collections import Counter,defaultdict
P=Path(__file__).parent;N=1027

def returns(S):
 result=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   d=0
   while d<min(len(S[i]),len(S[j])) and S[i][d]==S[j][d]:d+=1
   if d==0 or d==min(len(S[i]),len(S[j])):continue
   for lag in range(1,min(65,min(len(S[i]),len(S[j]))-d)):
    result[lag-1]+=S[i][d+lag]==S[j][d+lag]
 return result

def no_leak(rows):
 assert not ({z['source_trial'] for z in rows if z['split']=='train'} & {z['source_trial'] for z in rows if z['split']=='test'})

def check(z,compare=False):
 k=z['key'];S=z['S'];pt=z['pt'];read=k['read'];acts=k['actions'];D=k['deck'];lens=list(map(len,S))
 assert sum(lens)==N and sorted(D)==list(range(83)) and len(set(read))==len(read)
 inv=[]
 for a,u in enumerate(acts):
  assert sorted(u)==list(range(83)) and all(u[p]!=read[a] for p in read)
  v=[0]*83
  for p,x in enumerate(u):v[x]=p
  inv.append(v)
 for word,orig in zip(S,pt):
  pos=[0]*83
  for p,x in enumerate(D):pos[x]=p
  decoded=[]
  for c in word:
   a=read.index(pos[c]);decoded.append(a);pos=[inv[a][p] for p in pos]
  assert decoded==orig
  # Independent label-location encoding from supplied plaintext.
  pos=[0]*83
  for q,label in enumerate(D):pos[label]=q
  encoded=[]
  for a in orig:
   encoded.append(pos.index(read[a]));pos=[inv[a][q] for q in pos]
  assert encoded==word
 for e in z['copy_events']:
  i,j,s,t,L=e['body'],e['source_body'],e['at'],e['source_start'],e['length']
  assert j<i and pt[i][s:s+L]==pt[j][t:t+L]==e['tokens']
 protected=[24,24,24,5,9,5,20,20,20]
 assert all(e['at']>protected[e['body']] and e['length']>0 for e in z['copy_events'])
 sites=[(e['body'],u) for e in z['copy_events'] for u in range(e['at'],e['at']+e['length'])]
 assert len(sites)==len(set(sites))==z['K']==[0,103,205,308,411,514][z['c']]
 H=hits(S);g=graph(lens,H);assert g==bfs(lens,H)
 if compare:
  old={(h['i'],h['j'],h['start'],h['other_start'],h['length']) for h in z['H']}
  assert set(H)==old,(len(H),len(old), list(set(H)^old)[:3])
  assert g[2]==z['score']['rank']
 return {'uid':z['uid'],'group':z['group'],'c':z['c'],'id':z['id'],'arm':z['arm'],'language':z['language'],'split':z['split'],'source_trial':z['source_trial'],'rank':g[2],'R':g[0],'J':g[1],'P':len(H),'returns':returns(S)}

def audit(path,out,old=False):
 t=time.monotonic();rows=[];ident=set();paired={};keys={}
 with open(path) as f:
  for line in f:
   z=json.loads(line)
   if old and z['group'] not in (0,1):continue
   assert z['uid'] not in ident;ident.add(z['uid'])
   g=z['group'];c=z['c'];k=z['key'];common=json.dumps([k['deck'],k['read'],k['regionF'],k['regionN']]);body=json.dumps(z['pt'])
   if g in keys:assert keys[g]==common
   else:keys[g]=common
   if (g,c) in paired:assert paired[g,c]==body
   else:paired[g,c]=body
   rows.append(check(z,old))
 expected=36 if old else 72 if 'pilot' in str(path) else 576
 assert len(rows)==expected
 (P/out).write_text(json.dumps(rows,indent=1)+'\n')
 print('PASS',len(rows),'seconds',round(time.monotonic()-t,2),flush=True)

def finish():
 rows=json.loads((P/'FEATURES.json').read_text());assert len(rows)==576
 for g in range(32):
  r=[z for z in rows if z['group']==g];assert len(r)==18 and len({(z['c'],z['id']) for z in r})==18
  assert all(z['split']==('train' if g<16 else 'test') for z in r)
 no_leak(rows)
 models={m:fit([(z['rank'],F(z['c'],10)) for z in rows if z['id']==m and z['split']=='train']) for m in ('TC','O3','Q4')}
 result={}
 for m,curve in models.items():
  result[m]={}
  for c in range(6):
   r=[z for z in rows if z['id']==m and z['c']==c and z['split']=='test'];assert len(r)==16
   preds=[predict(curve,z['rank']) for z in r];err=[x-F(c,10) for x in preds]
   result[m][str(c)]={'within':sum(abs(e)<=F(7,100) for e in err),'mae':float(sum(map(abs,err),F())/16),'bias':float(sum(err,F())/16),'confusion':[sum(grid(x)==j for x in preds) for j in range(6)],'predictions':[str(x) for x in preds]}
 paired={}
 test=[z for z in rows if z['split']=='test']; tc=models['TC']
 for m in ('O3','Q4'):
  paired[m]={}
  for c in range(6):
   ds=[]
   for group in range(16,32):
    a=next(z for z in test if z['group']==group and z['c']==c and z['id']==m)
    b=next(z for z in test if z['group']==group and z['c']==c and z['id']=='TC')
    ds.append(predict(tc,a['rank'])-predict(tc,b['rank']))
   paired[m][str(c)]={'mean':float(sum(ds,F())/16),'max_absolute':float(max(map(abs,ds)))}
 arms={}
 for arm in 'ABCDE':
  rr=[z for z in test if z['arm']==arm and z['id']=='TC'];ee=[predict(tc,z['rank'])-F(z['c'],10) for z in rr]
  arms[arm]={'n':len(rr),'within':sum(abs(e)<=F(7,100) for e in ee),'mae':float(sum(map(abs,ee),F())/len(ee)),'bias':float(sum(ee,F())/len(ee)),'confusion':[[sum(grid(predict(tc,z['rank']))==j for z in rr if z['c']==c) for j in range(6)] for c in range(6)]}
 gate=all(result['TC'][str(c)]['within']>=13 for c in (2,3,4))
 (P/'RESULTS.json').write_text(json.dumps({'table':result,'gate':gate,'paired_TC_curve':paired,'TC_arm':arms,'models':{m:[[x,str(y)] for x,y in v] for m,v in models.items()}},indent=2)+'\n')
 print('gate',gate)
if __name__=='__main__':
 if sys.argv[1]=='replay':audit('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/copy_fraction_estimator_20261029/generated/pilot_packets.jsonl','REPLAY.json',True)
 elif sys.argv[1]=='pilot':audit(P/'generated/pilot_packets.jsonl','PILOT_FEATURES.json')
 elif sys.argv[1]=='main':audit(P/'generated/main_packets.jsonl','FEATURES.json')
 elif sys.argv[1]=='finish':finish()
