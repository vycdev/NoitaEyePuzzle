import json,hashlib,sys,time,itertools,os
from core import comp,inv,relative,runs,classify
ROOT=os.path.dirname(__file__); G=os.path.join(ROOT,'generated')
FILES=[('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','89b8d4c102af07be0d537049de6777bee3dba56d65486384ec5982e2c85b69f7'),('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','64201cdf737ed470a750de6ebe8f62f9d6e57861868d3ba722690b0deea8b8ff'),('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','aa1cf2b0f88f1bf9e11fc5646008ffcede9b95b42809ee967db952bb01875d9a')]
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def load():
 found=[]
 for ix,(path,sha) in enumerate(FILES):
  assert hashlib.sha256(open(path,'rb').read()).hexdigest()==sha
  for line in open(path):
   x=json.loads(line)
   if (ix==0 and x['id']=='Q4' and x['stage']=='screen' and not x['control']) or (ix==1 and x['trial']==166000277 and x['id']=='TB3') or (ix==2 and x['trial']==124200071 and x['id']=='O3'):found.append(x)
 assert len(found)==130 and len({(x['id'],x['trial']) for x in found})==130
 assert sum(x['id']=='Q4' for x in found)==128
 return found
def replay(p):
 k=p['key']; deck0=k['deck']; read=k['read']; actions=k['actions']; n=len(deck0)
 assert sorted(deck0)==list(range(n)) and len(set(read))==len(read)
 assert all(sorted(u)==list(range(n)) for u in actions)
 assert digest(k)==p['key_hash'] and digest(p['pt'])==p['source_hash']
 states=[]
 for seq,expected in zip(p['pt'],p['S']):
  d=deck0[:]; st=[]; out=[]; queue=[-1]*4
  for a in seq:
   assert 0<=a<len(read);st.append((tuple(d),tuple(queue)));c=d[read[a]];out.append(c)
   if p['id']=='Q4':
    S=k['activeS'];q=k['quarantine'];j=S.index(read[a]); temp=[d[z] for z in S]; tmp=temp[j];temp[j]=temp[q[0]];temp[q[0]]=temp[q[1]];temp[q[1]]=temp[q[2]];temp[q[2]]=temp[q[3]];temp[q[3]]=tmp
    assert tuple(temp)==tuple(d[z] for z in actions[a]);d=temp
   else:d=[d[z] for z in actions[a]]
   queue=queue[1:]+[c]
  assert out==expected and len(out)==len(expected);states.append(st)
 return states
def packet_rows(p):
 st=replay(p); result=[]; key=p['key']; actions=key['actions'];read=key['read'];n=len(key['deck']);ident=tuple(range(n))
 for i,j in itertools.combinations(range(len(p['S'])),2):
  l,r=p['S'][i],p['S'][j]; end=min(len(l),len(r));fork=next((t for t in range(end) if l[t]!=r[t]),end)
  if fork==0 or fork==end:continue
  for scope,hi in [('lag64',min(end,fork+65)),('body',end)]:
   for start,stop,cl,cr in runs(l,r,fork+1,hi):
    dl,ql=st[i][start];dr,qr=st[j][start];delta=relative(dl,dr); A=B=ident; witnesses=[]
    for t in range(start,stop):
     a=p['pt'][i][t];b=p['pt'][j][t];x=A[read[a]];y=B[read[b]]
     assert delta[y]==x and dl[x]==dr[y] and l[t]==r[t]
     witnesses.append([t,a,b,x,y,delta[y],l[t]])
     A=comp(A,actions[a]);B=comp(B,actions[b])
    pa=p['pt'][i][start:stop];pb=p['pt'][j][start:stop];support=[z for z,v in enumerate(delta) if z!=v]
    result.append(dict(id=p['id'],trial=p['trial'],scope=scope,i=i,j=j,fork=fork,start=start,stop=stop,clip_left=cl,clip_right=cr,plaintext_equal=[a==b for a,b in zip(pa,pb)],deck_equal=not support,full_state_equal=not support and ql==qr,delta=list(delta),support=support,transported_left=sorted(set(w[3] for w in witnesses)),transported_right=sorted(set(w[4] for w in witnesses)),witnesses=witnesses,relation=classify(delta,pa,pb)))
 return result
def validate_rows(rows,expected=None):
 seen=set()
 for r in rows:
  z=(r['id'],r['trial'],r['scope'],r['i'],r['j'],r['start'],r['stop']);assert z not in seen;seen.add(z)
  d=r['delta'];assert sorted(d)==list(range(len(d)));assert r['support']==[i for i,x in enumerate(d) if i!=x];assert r['deck_equal']==(not r['support'])
  assert r['stop']-r['start']>=8 and len(r['witnesses'])==r['stop']-r['start']==len(r['plaintext_equal'])
  assert r['relation']==('R4' if not all(r['plaintext_equal']) else 'R2' if r['deck_equal'] else 'R3')
  for w in r['witnesses']:assert 0<=w[3]<len(d) and 0<=w[4]<len(d) and d[w[4]]==w[3]==w[5]
  assert r['transported_left']==sorted({w[3] for w in r['witnesses']}) and r['transported_right']==sorted({w[4] for w in r['witnesses']})
 if expected is not None:assert len(rows)==expected
 return True
def export(path,rows):
 with open(path,'x') as f:
  for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
def finalize(path,expected):
 with open(path) as f:
  raw=f.read();assert not raw or raw.endswith('\n');rows=[json.loads(l) for l in raw.splitlines()]
 validate_rows(rows,expected);return rows
if __name__=='__main__':
 mode=sys.argv[1];packets=load(); t=time.monotonic()
 if mode=='pilot':
  bylang={lang:[p for p in packets if p['id']=='Q4' and p['language']==lang][:2] for lang in ('en','fi')};chosen=bylang['en']+bylang['fi']; assert len(chosen)==4
  from audit import audit
  rows=[]
  for p in chosen:
   rs=packet_rows(p);audit(p,rs);rows.extend(rs)
  validate_rows(rows);elapsed=time.monotonic()-t
  print(json.dumps({'ids':[(p['id'],p['trial'],p['language']) for p in chosen],'runs':len(rows),'seconds':elapsed,'conservative_minutes':(elapsed*130/4*3+1200)/60}));assert (elapsed*130/4*3+1200)<=5400
 elif mode=='census':
  rows=[]
  for p in packets:rows.extend(packet_rows(p))
  path=os.path.join(G,'rows.jsonl');export(path,rows);finalize(path,len(rows));print(json.dumps({'packets':len(packets),'runs':len(rows),'seconds':time.monotonic()-t}))
