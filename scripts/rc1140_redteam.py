"""Independent forward DFS over every paid naming and all27source choices."""
from rc1140_support import *

def partial(cls,model,ct,n=83,A=27,cap=60):
 kind,mid,K,acts,sz,ctx=spec(cls,model,n,A);lib=__import__('rc1140_engine').LIB;fn=lib.rc_partial;fn.argtypes=[C.c_int]*5+[C.c_void_p]*4+[C.c_int,C.c_double,C.c_void_p,C.c_void_p];out=arr([0]*(3*K*n*n));info=(C.c_int64*2)();tick=time.monotonic();rc=fn(kind,mid,n,A,K,acts,sz,ctx,arr(ct),len(ct),cap,out,info);keys=[list(out[3*i:3*i+3]) for i in range(info[1])];return dict(status='COMPLETE' if rc==0 else 'CAPPED',keys=keys,nodes=info[0],seconds=time.monotonic()-tick)

def literal35(family,mask,key,text,n=83,A=27,switch=49):
 # Direct card-position pushes; no production encrypter or checker call.
 u,v=key;answer=[]
 def twist(x):
  j,r=divmod(x,3)
  return x+(1 if r==1 else -1) if r in [1,2] and (mask>>j&1) else x
 for b,word in enumerate(text):
  locations=list(range(n));q=0;row=[]
  for t,a in enumerate(word):
   raw=locations.index(3*a) if family=='DECK' else (q+3*a)%n
   if t>=switch:
    chart=list(range(n))
    if b:random.Random(1135000000+1000*n+b).shuffle(chart)
    raw=chart[raw]
   row.append((u*raw+v)%n)
   if family=='DECK':locations=[(x-1)%n if a%2==0 else twist((twist(x)-1)%n) for x in locations]
   else:q=(q+1)%n if a%2==0 else twist((twist(q)+1)%n)
  answer.append(row)
 return answer

def inventories():
 rows=[]
 for file,fam in [(C35/'initial3_screen.jsonl','FINITE'),(C35/'part_deck_screen.jsonl','DECK')]:
  for line in file.open():
   r=json.loads(line)
   if r['family']==fam:rows.append(r)
 assert len(rows)==32767 and len({r['id'] for r in rows})==32767
 return rows

def controls():
 rows=[]
 for i in range(12):
  cls=['FINITE','DECK'][i%2];n=[5,7][i%2];A=2;H=4;mask=i%2;rng=random.Random(1140301000+i);key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(H)]];ct=literal35(cls,mask,key,pt,n,A,99)[0];ct[i%H]=-1;actual=partial(cls,mask,ct,n,A);expected=[]
  for u in range(1,n):
   if math.gcd(u,n)>1:continue
   for v in range(n):
    if any(all(g<0 or cy[t]==g for t,g in enumerate(ct)) for word in itertools.product(range(A),repeat=H) for cy in literal35(cls,mask,[u,v],[word],n,A,99)):expected.append([0,u,v])
  assert actual['status']=='COMPLETE' and actual['keys']==expected,(i,actual,expected)
  assert literal35(cls,mask,key,pt,n,A)==GRAM['encode'](cls,mask,key,pt,n,A)
  rows.append(dict(case=i,n=n,A=A,cls=cls,mask=mask,all_source_words=2**H,complete_keys_equal=True,keys=len(expected)))
 faults=[]
 for i,cls in enumerate(['FINITE','DECK']):
  proof='FINITE: each advance lies in{1,2,-1}; translating the bank{0,3,...,78}by each advance is disjoint.' if cls=='FINITE' else 'DECK: T fixes every bank site; T*R*T sends the bank outside itself. After emit then update the just-read card cannot occupy any reader.'
  write(R/f'REDTEAM_FAULT_PREMISE_{i}_1140.json',dict(before_call=True,cls=cls,proof=proof))
  rr=partial(cls,1,[7,7]);assert rr['status']=='COMPLETE' and not rr['keys'];faults.append(dict(cls=cls,complete_empty=True,proof=proof))
 # Seven context rules get an independent literal full-key/source enumeration too.
 ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns)
 context_controls=[]
 for j,model in enumerate([r['design'] for r in read(R95/'KILL_TABLE1137.json')['rows'] if r['screen']=='EYE_FULL_DOMAIN']):
  n=5;A=2;rng=random.Random(1140302000+j);word=[rng.randrange(A) for _ in range(4)];ct=ns['literal'](model,[j%4,1,2],[word],n,A,99)[0];ct[j%4]=-1;actual=partial('1137',model,ct,n,A);expected=[]
  for k in range(4):
   for u in range(1,n):
    for v in range(n):
     if any(all(g<0 or cy[t]==g for t,g in enumerate(ct)) for w in itertools.product(range(A),repeat=4) for cy in ns['literal'](model,[k,u,v],[w],n,A,99)):expected.append([k,u,v])
  assert actual['status']=='COMPLETE' and actual['keys']==expected,(model,actual,expected)
  context_controls.append(dict(model=model,n=n,A=A,complete_keys_equal=True,keys=len(expected)))
 write(R/'REDTEAM_CONTROLS1140.json',dict(status='PASS',reduced=rows,context_controls=context_controls,independently_proved_faults=faults,imports_1135_checker=False,method='Independent literal encrypter plus plain forward DFS; at every omitted cell enumerate all27source choices, no parity trie, inverse decode, language pruning or imported1135checker.'))

def main():
 clock('stage2_before');build();controls();rows=inventories();rng=random.Random(1140300000);groups=[]
 for cls in ['FINITE','DECK']:
  domain=[r for r in rows if r['family']==cls and r['status']=='CORE_EXCLUDED'];assert len(domain)>=200;groups.extend((f'CORESCREEN2_{cls}',r,None) for r in rng.sample(domain,200))
 dead=rng.sample(read(R35/'SCREEN_INITIAL_COMPLETE_1135.json')['survivors'],100)
 for r in dead:
  proof=read(C35/f'cores/{r["id"]}.json');core=[-1]*(1+max(f['clock'] for f in proof['core']))
  for f in proof['core']:assert f['body']==0;core[f['clock']]=f['glyph']
  groups.append(('Eye_DEAD_DECK',r,core))
 for r in read(R95/'EYE_CENSUS1137.json')['rows']:groups.append(('Eye_DEAD_1137',dict(id=r['model'],family='1137',model=r['model']),[-1 if g is None else g for g in r['core']['core'][0]]))
 committed=read(R35/'ORDERED_INVENTORY1135.json')['ordered_cores'][0];prefix=[f['glyph'] for f in committed];records=[];disagree=[];op=G/'redteam_rows.jsonl';op.write_text('')
 for index,(group,r,core) in enumerate(groups):
  cls=r['family'];model=r.get('mask',r.get('model'));ct=prefix if core is None else core;res=partial(cls,model,ct,cap=60);assert res['status']=='COMPLETE',('REDTEAM_TIME_CAP',group,r['id'],res)
  row=dict(group=group,id=r['id'],cls=cls,model=model,cells=ct,returned_keys=len(res['keys']),agreement=not res['keys'],nodes=res['nodes'],seconds=res['seconds']);records.append(row)
  if res['keys']:
   dis=dict(row,keys=res['keys'],status='RED_TEAM_DISAGREES');disagree.append(dis);write(R/'RED_TEAM_DISAGREES1140.json',dict(report_first=True,designs=disagree));checkpoint('RED_TEAM_DISAGREES freeze re-admitted design')
  with op.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if (index+1)%25==0:print('REDTEAM',index+1,len(groups),flush=True)
 summary={g:dict(tested=sum(r['group']==g for r in records),agreed=sum(r['group']==g and r['agreement'] for r in records),disagreed=sum(r['group']==g and not r['agreement'] for r in records)) for g in sorted({r['group'] for r in records})}
 write(R/'REDTEAM1140.json',dict(status='RED_TEAM_DISAGREES' if disagree else 'AGREES',seed=1140300000,groups=summary,re_admitted=disagree,controls=pin(R/'REDTEAM_CONTROLS1140.json'),details=pin(op),checker=pin(ROOT/'scripts/rc1140_native.cpp'),new_Eye_imports=0));clock('stage2_complete',groups=summary);checkpoint('stage2 independent forward DFS admission and death audit')
if __name__=='__main__':main()
