import json, hashlib, pathlib, time, itertools, collections, sys, datetime
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
ROOT=P.parents[1]; ROLES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split(); LENS=[98,102,117,101,136,123,118,119,113]
BASES={'597':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030'), '598':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030')}
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def clock(stage):
 with (G/'clock.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def auth():
 pins=json.loads((ROOT/'results/saved_long_run_state_anatomy_20261030/INPUT_AUTHENTICATION.json').read_text()); out=[]
 for item in pins['files']:
  path=pathlib.Path(item['file']); b=path.read_bytes(); h=hashlib.sha256(b).hexdigest(); manifest=json.loads(pathlib.Path(item['original_manifest']).read_text()); assert h==item['sha256'] and len(b)==item['bytes']; assert h in json.dumps(manifest),str(path)
  out.append({'file':str(path),'sha256':h,'bytes':len(b),'original_manifest_match':True})
 save('AUTH.json',out)
def scan(a,b):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
 if d==0 or d==n:return d,[]
 end=min(n,d+65); out=[]; s=None
 for i in range(d+1,end):
  if a[i]==b[i] and s is None:s=i
  if a[i]!=b[i] and s is not None:out.append((s,i-1));s=None
 if s is not None:out.append((s,end-1))
 return d,out
def scan2(a,b):
 n=min(len(a),len(b)); d=0
 while d<n and a[d]==b[d]:d+=1
 if d in (0,n):return d,[]
 bits=[a[i]==b[i] for i in range(d+1,min(n,d+65))]; out=[]; pos=d+1
 for yes,group in itertools.groupby(bits):
  length=sum(1 for _ in group)
  if yes:out.append((pos,pos+length-1))
  pos+=length
 return d,out
def machine(k,seq,inverse=False, capture=False, fault=None):
 D=k['deck'][:]; n=len(D); A=len(k['read']); loc=[0]*n
 for i,v in enumerate(D):loc[v]=i
 h=[]; q=[None]*k['d']; last=None; out=[]; trace=[]
 for a in seq:
  shift=0 if k['kind']=='K0' else sum(h) if k['kind']=='LF4' else sum(x+1 for x in q if x is not None)
  if fault=='history' and k['kind']=='LF4':shift=0
  sites=[k['read'][(shift-x if k['kind']=='LF4' else shift+x)%A] for x in range(A)]
  gi=next((i for i,s in enumerate(sites) if (loc[last]==s if inverse else D[s]==last)),None) if last is not None and k['guard'] and fault!='guard' else None
  raw=sites[a]; effective=k['spare'] if gi==a else raw
  if inverse:
   value=next(v for v,p in enumerate(loc) if p==effective)
  else:value=D[effective]
  old=a if k['kind']!='QT' or fault=='immediate' else q[0]
  if capture:trace.append({'source':a,'raw':raw,'effective':effective,'guard_index':gi,'selected_guard':gi==a,'deck':D[:] if not inverse else [next(v for v,p in enumerate(loc) if p==i) for i in range(n)],'history':h[:],'queue':q[:],'last':last,'commit':old,'output':value})
  perm=k['S'] if old is None else k['actions'][old]
  if inverse:
   invp=[0]*n
   for i,p in enumerate(perm):invp[p]=i
   loc=[invp[p] for p in loc]
  else:D=[D[p] for p in perm]
  if k['kind']=='QT':q=q[1:]+[a]
  if k['kind']=='LF4':h=(h+[a])[-3:]
  last=value;out.append(value)
 return out,trace

def fixtures():
 checks=[]
 for length in (10,11,12,13,14):
  a=[0]*80;b=[0,1]+[0]*length+[1]*(78-length);d,r=scan(a,b);assert (d,r)==(1,[(2,1+length)]) and scan2(a,b)==(d,r);checks.append(length)
 a=[0]*100;b=[0,1]+[1]*63+[0]*35;assert scan(a,b)[1]==[(65,65)]
 assert scan([0,0],[1,0])[1]==[] and scan([0,0],[0,0])[1]==[]
 assert scan([0,1,0,0],[0,2,0])[1]==[(2,2)] and scan([0,1,2],[0,2,3])[1]==[]
 # Separate runs cannot concatenate across pairs; an unshifted window incorrectly admits index 65 after fork 1.
 assert scan([0]*80,[0,1]+[1]*62+[0]*16)[1]==[(64,65)]
 assert scan([0,1,0],[0,2,0])[1]==[(2,2)]
 # Full-size synthetic outputs test the actual scanners and consumer, without claiming legal keys.
 packets=[]
 for i in range(832):
  S=[[x]*n for x,n in enumerate(LENS)]; S[1][0]=0; S[1][1]=1
  if i==0:S[1][2:13]=[0]*11; S[1][13:]=[1]*(LENS[1]-13)
  else:S[1][2:]=[1]*(LENS[1]-2)
  # other role pairs are identical or fork at zero; consume all their actual intervals as well
  packets.append({'study':'fixture','trial':i,'id':'plant','language':'en','S':S})
 records=collect(packets,physical=False); hits=[x for x in records if x['length']>=11]
 assert len(hits)==1 and (hits[0]['start'],hits[0]['end'])==(2,12)
 c=consumer(records,packets);assert sum(x['count'] for x in c['cells'])==1
 save('CONTROLS.json',{'status':'PARTIAL','literal_lengths':checks,'window_truncation_zero_identical_no_returns':'PASS','full_832_synthetic_consumer':'PASS','missing':'hand-enumerated physical/fault witnesses, all writer failure states'})

def collect(packets,physical=False):
 rec=[]
 for p in packets:
  S=p['S']; assert len(S)==9 and [len(x) for x in S]==LENS
  for i,j in itertools.combinations(range(9),2):
   d,r=scan(S[i],S[j]); d2,r2=scan2(S[i],S[j]);assert (d,r)==(d2,r2),(p['trial'],p['id'],i,j)
   for a,b in r:rec.append({'study':p['study'],'trial':p['trial'],'family':p['id'],'language':p['language'],'pair':[ROLES[i],ROLES[j]],'indices':[i,j],'fork':d,'start':a,'end':b,'length':b-a+1})
 return rec

def consumer(records,packets):
 counts=collections.Counter((r['study'],r['family'],r['language'],tuple(r['pair'])) for r in records if r['length']>=11)
 groups=sorted(set((p['study'],p['id'],p['language']) for p in packets))
 cells=[{'study':s,'family':f,'language':l,'pair':[ROLES[i],ROLES[j]],'count':counts[s,f,l,(ROLES[i],ROLES[j])]} for s,f,l in groups for i,j in itertools.combinations(range(9),2)]
 return {'cells':cells,'runs':[r for r in records if r['length']>=11]}
def load():
 packets=[]
 for study,base in BASES.items():
  with (base/'generated/main/packets.jsonl').open() as f:
   for line in f:
    p=json.loads(line);assert not p.get('control');p['study']=study;packets.append(p)
 assert collections.Counter(p['study'] for p in packets)=={'597':320,'598':512}
 return packets
if __name__=='__main__':
 clock('start');auth();clock('authenticated');fixtures();clock('partial_controls');print('partial controls complete; dependent pilot and census barred until remaining controls pass')
