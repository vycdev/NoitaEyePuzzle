import core, json, subprocess, itertools, math, hashlib, sys, pathlib, time
P=pathlib.Path(__file__).resolve().parent

def factors(k,m):
 if k['pairs'] is not None: return k['pairs']
 n=len(k['D']); inv=[0]*n
 for i,x in enumerate(k['S']): inv[x]=i
 out=[]
 for u in k['U']:
  target=[inv[x] for x in u]; row=list(range(n)); fs=[]
  for i,x in enumerate(target):
   if row[i]!=x:
    j=row.index(x); row[i],row[j]=row[j],row[i]; fs.append([i,j])
  assert row==target and len(fs)<=m and (m-len(fs))%2==0
  while len(fs)<m: fs.extend([[0,1],[0,1]])
  out.append(fs)
 return out

def scatter(deck,read,acts,word):
 d=list(deck); result=[]
 for a in word:
  result.append(d[read[a]])
  inverse=[0]*len(d)
  for new,old in enumerate(acts[a]): inverse[old]=new
  nd=[None]*len(d)
  for old,card in enumerate(d): nd[inverse[old]]=card
  d=nd
 return result

def verify(n,reads,banks,parent):
 roots=set(reads); assert set(parent)==set(range(n))
 for q in parent:
  seen=set(); x=q
  while parent[x] is not None:
   assert x not in seen; seen.add(x)
   p,a=parent[x]; assert len(banks[a])==1 and banks[a][0][0][p]==x
   x=p
  assert x in roots
 assert all(parent[r] is None for r in roots)

def run(row):
 packet=row['packet']; k=row['key']; n=packet['N']; reads=k['r']; fs=factors(k,packet['m']); words=[x['pt'] for x in packet['known']]
 assert all(core.action(n,f,k['S'])==tuple(u) for f,u in zip(fs,k['U']))
 assert all(core.legal(n,reads,i,f,k['S']) for i,f in enumerate(fs))
 res=core.construct(n,reads,fs,words,k['S']); common,parents=core.closure(n,reads,res['banks']); full=len(parents)==n
 if full: verify(n,reads,res['banks'],parents)
 acts=[b[0][0] for b in res['banks']]; deck=k['D']
 for w,body in zip(words,packet['known']): assert scatter(deck,reads,acts,w)==body['ct']
 # Include base, first unused-deck swap and round-robin alternatives.
 unused=sorted(set(range(n))-res['initial']); menu=[(list(deck),list(acts),[-1,-1])]
 if len(unused)>=2:
  d=list(deck);a,b=unused[:2];d[a],d[b]=d[b],d[a];menu.append((d,list(acts),[-2,-2]))
 for j in range(1,max(map(len,res['banks']))):
  for i,bank in enumerate(res['banks']):
   if j<len(bank) and len(menu)<129:
    a=list(acts);a[i]=bank[j][0];menu.append((list(deck),a,[i,j]))
  if len(menu)>=129: break
 d=list(deck)
 if len(unused)>1:
  vals=[deck[x] for x in unused][::-1]
  for x,v in zip(unused,vals):d[x]=v
 joint=[b[-1][0] for b in res['banks']]; menu.append((d,joint,[-3,-3]))
 for deck2,acts2,desc in menu:
  for w,body in zip(words,packet['known']): assert scatter(deck2,reads,acts2,w)==body['ct'], (packet['id'],desc)
 return {'id':packet['id'],'initial':sorted(res['initial']),'queries':[sorted(q) for q in res['queries']],'layers':[[sorted(q) for q in ls] for ls in res['layers']], 'visits':res['visits'],'free':res['free'],'selected':res['selected'],'actions':[[list(x[0]) for x in bank] for bank in res['banks']],'factorial':math.factorial(len(unused)),'physical':res['count'],'functional':res['count'] if full else 'UNKNOWN','common':common,'parents':parents,'menu_descriptors':[x[2] for x in menu]}

if __name__=='__main__':
 rows=json.loads(subprocess.check_output(['node',str(P/'regenerate.cjs')]))['rows']
 which=sys.argv[1:]; start=time.monotonic(); output=[]
 for row in rows:
  if which and row['job']['id'] not in which: continue
  t=time.monotonic();output.append(run(row)); print(row['job']['id'],round(time.monotonic()-t,2),flush=True)
 path=P/'generated'/'CENSUS.json'; path.write_text(json.dumps(output,separators=(',',':'))+'\n');print('total',time.monotonic()-start,'sha256',hashlib.sha256(path.read_bytes()).hexdigest())
