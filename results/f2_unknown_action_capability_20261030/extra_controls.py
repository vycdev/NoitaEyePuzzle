from run364 import *
clock('before fresh toy and memory controls');rng=random.Random(364000020);rows=[]
for cyc in (False,True):
 n=7;A=2;m=2
 for j in range(2):
  S=list(range(n));rng.shuffle(S)
  if cyc:
   order=list(range(n));rng.shuffle(order);S=[0]*n
   for a,b in zip(order,order[1:]+order[:1]):S[a]=b
  else:
   while distance(S)==n-1:rng.shuffle(S)
  readers=rng.sample(range(n),A);U=[]
  for a in range(A):
   while True:
    t=list(range(n))
    for _ in range(m):x,y=rng.sample(range(n),2);t[x],t[y]=t[y],t[x]
    u=[S[t[i]] for i in range(n)]
    if all(u[b]!=readers[a] for b in readers):break
   U.append(u)
  D=list(range(n));rng.shuffle(D);k=dict(D=D,r=readers,S=S,U=U)
  p=dict(N=n,A=A,m=m,cell='generic-toy',known=[])
  for _ in range(2):
   pt=[rng.randrange(A) for _ in range(5)];p['known'].append(dict(pt=pt,ct=encrypt(k,pt)))
  f=fixed(k,{0},True);c=Compact(p,'F2',30,f);z=c.solve();conjugated=c.cycle_coordinates;c.s.delete();assert z['status']=='SAT';replay(z['key'],p);assert agrees(z['key'],f);assert all(encrypt(z['key'],b['pt'])==b['ct'] for b in p['known']);assert conjugated==cyc
  rows.append(dict(cycle=cyc,coordinate_change=conjugated,case=j,status=z['status']))
  # Corrupt fixed action: distance one violates even parity.
  kk=copy.deepcopy(k);t=list(range(n));t[0],t[1]=t[1],t[0];kk['U'][1]=[S[t[i]] for i in range(n)]
  c=Compact(p,'F2',30,fixed(kk,{0},True));z=c.solve();c.s.delete();assert z['status']=='UNSAT';rows.append(dict(cycle=cyc,case=j,corruption='parity',status=z['status']))
save('FRESH_TOYS.json',rows);clock('checkpoint fresh toy cases')
p,k=full_key(364000030,27,True,lengths=(5,6,7));rec=run_case('route_memory',p,fixed(k,set(),True),'F2',30,'ROUTE',{'F2_CONTROL_MEMORY_LIMIT':'1'})
rows=json.loads((O/'ROUTE_RECORDS.json').read_text())+[rec];save('ROUTE_RECORDS.json',rows);result=finalize(rows,'ROUTE.json');table(result,'ROUTE_TABLE.md');assert result['cases'][-1]['search']['status']=='UNKNOWN' and result['cases'][-1]['search']['reason']=='8GiB memory limit'
audit=json.loads((O/'ROUTE_AUDIT.json').read_text());audit['memory_unknown']='PASS: actual worker memory guard, threshold lowered only for control';save('ROUTE_AUDIT.json',audit)
again=finalize(rows,'generated/route_rebuild.json');assert result==again;clock('checkpoint memory and route rebuild')
