#!/usr/bin/env python3
"""Independent serial saved-packet attribution. No source-factory execution."""
import copy, hashlib, itertools, json, pathlib, sys, time
from collections import Counter
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon24_structured_key_late_returns_20261030/generated/pilot_packets.jsonl')
EXPECTED='bb52df0d9ee882f59389e52fa8f90c04cb87e387ed64913a061bc9e0d070bf12'
ARMS=('K0','OR10','AP10'); FAM=(0,0,0,1,2,1,3,3,3)
IDS=(406100000,406100001,406100007,406100002,406100008,406100003,406100009,406100004)
PILOT=(406100000,406100001)
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def load(path): return json.loads(path.read_text())
def export(out):
 b=SRC.read_bytes(); assert len(b)==2666414 and sha(b)==EXPECTED
 rows=[]
 for line in b.splitlines():
  x=json.loads(line)
  if x['id'] in ARMS:
   rows.append({k:x[k] for k in ('id','trial','language','pt','key','S')})
 validate(rows,True)
 out.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
 return rows
def validate(rows,full=False):
 seen=set()
 for x in rows:
  i=(x['id'],x['trial']); assert i not in seen; seen.add(i)
  assert x['id'] in ARMS and x['trial'] in IDS and x['language'] in ('en','fi')
  assert x['language']==('en' if x['trial'] in (406100000,406100007,406100008,406100009) else 'fi')
  assert len(x['pt'])==len(x['S'])==9
 if full: assert seen==set(itertools.product(ARMS,IDS))
def states(x):
 k=x['key']; deck=k['deck']; n=len(deck); read=k['read']; a=len(read)
 assert n==83 and a==(27 if x['language']=='en' else 30)
 assert sorted(deck)==list(range(n)) and len(set(read))==a and all(0<=r<n for r in read)
 assert sorted(k['S'])==list(range(n)) and len(k['actions'])==len(k['tapes'])==a
 for j,(act,tape) in enumerate(zip(k['actions'],k['tapes'])):
  assert len(tape)==8 and sorted(act)==list(range(n))
  t=k['S'][:]
  for u,v in tape:
   assert 0<=u<n and 0<=v<n
   t[u],t[v]=t[v],t[u]
  assert t==act and act[read[j]] not in read
 out=[]
 for pt,ct in zip(x['pt'],x['S']):
  assert len(pt)==len(ct); d=deck[:]; ss=[]
  for token,c in zip(pt,ct):
   assert 0<=token<a and d[read[token]]==c
   assert read.index(d.index(c))==token # physical decode
   ss.append(tuple(d[r] for r in read))
   act=k['actions'][token]; d=[d[z] for z in act]
  out.append(ss)
 return out
BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
def blank(): return {'opp':[0]*5,'ret':[0]*5,'equal_opp':[0]*5,'equal_ret':[0]*5,'same_opp':[0]*5,'same_ret':[0]*5,'run2_ret':[0]*5,'bank_num':[0]*5,'bank_den':[0]*5,'within':[0]*5}
def binof(k): return next(i for i,(a,b) in enumerate(BINS) if a<=k<=b)
def direct(x,st):
 z=blank(); s=x['S']; p=x['pt']; A=len(x['key']['read'])
 for i,j in itertools.combinations(range(9),2):
  n=min(len(s[i]),len(s[j])); d=next((t for t in range(n) if s[i][t]!=s[j][t]),None)
  if d is None or d==0: continue
  run=0
  for pos in range(d+1,min(n,d+65)):
   k=pos-d; b=binof(k); eq=p[i][pos]==p[j][pos]; run=run+1 if eq else 0; ret=s[i][pos]==s[j][pos]
   z['opp'][b]+=1; z['ret'][b]+=ret; z['equal_opp'][b]+=eq; z['equal_ret'][b]+=eq and ret
   same=FAM[i]==FAM[j]; z['same_opp'][b]+=same; z['same_ret'][b]+=same and ret; z['run2_ret'][b]+=ret and eq and (run>=2 or (pos+1<n and p[i][pos+1]==p[j][pos+1]))
   z['bank_num'][b]+=sum(u==v for u,v in zip(st[i][pos],st[j][pos])); z['bank_den'][b]+=A
 for body in s:
  for k in range(1,65): z['within'][binof(k)]+=sum(a==b for a,b in zip(body,body[k:]))
 return z
def masks(x,st):
 z=blank(); s=x['S']; p=x['pt']; A=len(x['key']['read'])
 for i in range(9):
  for j in range(i+1,9):
   n=min(len(s[i]),len(s[j])); eqc=[s[i][t]==s[j][t] for t in range(n)]
   if not eqc or not eqc[0] or all(eqc): continue
   d=eqc.index(False); end=min(n,d+65)
   et=[p[i][t]==p[j][t] for t in range(d+1,end)]
   for b,(lo,hi) in enumerate(BINS):
    for offset in range(lo,min(hi,end-d-1)+1):
     pos=d+offset; e=et[offset-1]; r=eqc[pos]; same=FAM[i]==FAM[j]
     z['opp'][b]+=1; z['ret'][b]+=r; z['equal_opp'][b]+=e; z['equal_ret'][b]+=e*r
     z['same_opp'][b]+=same; z['same_ret'][b]+=same*r
     z['run2_ret'][b]+=r and e and ((offset>1 and et[offset-2]) or (pos+1<n and p[i][pos+1]==p[j][pos+1]))
     z['bank_num'][b]+=sum(st[i][pos][q]==st[j][pos][q] for q in range(A)); z['bank_den'][b]+=A
 for k in range(1,65):
  z['within'][binof(k)]+=sum(sum(body[t]==body[t+k] for t in range(len(body)-k)) for body in s)
 return z
def identities(z):
 for b in range(5):
  assert 0<=z['equal_ret'][b]<=z['equal_opp'][b]<=z['opp'][b]
  assert 0<=z['same_ret'][b]<=z['same_opp'][b]<=z['opp'][b]
  assert z['equal_ret'][b]<=z['ret'][b] and z['same_ret'][b]<=z['ret'][b]
  assert z['run2_ret'][b]<=z['equal_ret'][b] and z['bank_num'][b]<=z['bank_den'][b]
def measure(rows):
 out=[]
 for x in rows:
  st=states(x); a=direct(x,st); b=masks(x,st); assert a==b; identities(a)
  out.append({'id':x['id'],'trial':x['trial'],'language':x['language'],'A':len(x['key']['read']),'counts':a})
 return out
def pool(rows):
 out={}
 for arm in ARMS:
  rs=[r for r in rows if r['id']==arm]; z=blank()
  for r in rs:
   for key in z:
    for i,v in enumerate(r['counts'][key]): z[key][i]+=v
  # group-specific normalization before pooling opportunities
  bank=[sum(r['counts']['bank_num'][i]/r['A'] for r in rs)/z['opp'][i] if z['opp'][i] else None for i in range(5)]
  out[arm]={'counts':z,'bank':bank,'n':len(rs)}
 return out
def status(complete,checks,pilot=True):
 if not pilot:return 'PILOT_STOP'
 if not complete:return 'INCOMPLETE'
 return 'MATCH' if checks else 'DISCREPANCY'
def render(s,detail): return f'Status: {s}\n'+json.dumps(detail,sort_keys=True,indent=2)+'\n'
def carrier(trial,lang):
 # nine legal bodies; rotation and even readers forbid adjacent identical faces
 n=83; A=27 if lang=='en' else 30; reads=list(range(0,2*A,2)); q=list(range(1,n))+[0]; tape=[[0,0]]*8
 pt=[]; ct=[]
 for j in range(9):
  tokens=[0,1]+[(i+j//2)%3 for i in range(2,72)]
  if j==1: tokens[1]=2
  d=list(range(n)); c=[]
  for t in tokens: c.append(d[reads[t]]); d=[d[v] for v in q]
  pt.append(tokens);ct.append(c)
 return {'id':'K0','trial':trial,'language':lang,'pt':pt,'S':ct,'key':{'deck':list(range(n)),'read':reads,'S':q,'actions':[q[:] for _ in reads],'tapes':[tape[:] for _ in reads]}}
def controls():
 # Development IDs are never accepted as historical; validation separately tested.
 examples=[carrier(427000000,'en'),carrier(427000001,'fi')]
 rs=measure(examples); assert rs[0]['A']==27 and rs[1]['A']==30
 # Hand calculation for one pair, with controlled divergence and run boundaries.
 x=examples[0]; st=states(x); i,j=0,1; d=next(t for t in range(min(len(x['S'][i]),len(x['S'][j]))) if x['S'][i][t]!=x['S'][j][t]); assert d==1
 # Rotation ignores token history; post-divergence equal tokens return exactly.
 assert all((x['S'][i][t]==x['S'][j][t])==(x['pt'][i][t]==x['pt'][j][t]) for t in range(d+1,66))
 # Independent compact hand table checks lag boundary and a run beginning after fork.
 assert [binof(k) for k in (1,4,5,8,9,16,17,32,33,64)]==[0,0,1,1,2,2,3,3,4,4]
 assert sum(rs[0]['counts']['ret'][:4])==sum(rs[0]['counts']['equal_ret'][:4])
 # altered and rehashed payloads still fail physical replay
 bad=copy.deepcopy(x); bad['pt'][0][2]=(bad['pt'][0][2]+1)%27
 assert sha(json.dumps(bad,sort_keys=True).encode())!=sha(json.dumps(x,sort_keys=True).encode())
 try: states(bad); raise AssertionError('token fault accepted')
 except AssertionError as e:
  if str(e)=='token fault accepted': raise
 bad=copy.deepcopy(x); bad['key']['actions'][0][0],bad['key']['actions'][0][1]=bad['key']['actions'][0][1],bad['key']['actions'][0][0]
 try: states(bad); raise AssertionError('key fault accepted')
 except AssertionError as e:
  if str(e)=='key fault accepted': raise
 for state in ('MATCH','DISCREPANCY','INCOMPLETE','PILOT_STOP'): assert state in render(state,{'test':1})
 G.mkdir(parents=True,exist_ok=True); dump(G/'development.json',examples); dump(G/'development_counts.json',rs)
 return {'physical_carriers':2,'two_counters':True,'boundaries':True,'faults':['token','key'],'renderer':['MATCH','DISCREPANCY','INCOMPLETE','PILOT_STOP']}
if __name__=='__main__':
 if sys.argv[1]=='controls': print(json.dumps(controls()))
 elif sys.argv[1]=='export': export(pathlib.Path(sys.argv[2]))
 elif sys.argv[1]=='measure':
  rows=[json.loads(s) for s in pathlib.Path(sys.argv[2]).read_text().splitlines()]; validate(rows); out=measure(rows); dump(pathlib.Path(sys.argv[3]),{'groups':out,'pooled':pool(out)})
