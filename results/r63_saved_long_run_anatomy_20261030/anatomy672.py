import json, pathlib, itertools, collections, datetime, time, sys, hashlib
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; G.mkdir(exist_ok=True)
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
ARMS=['R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0']
def stamp(stage,**kw):
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),**kw))+'\n')
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def bounds(a,b):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
 return (d,min(n,d+65)) if 0<d<n else None
def scan_loop(a,b):
 z=bounds(a,b)
 if z is None:return []
 d,end=z;i=d+1;out=[]
 while i<end:
  if a[i]!=b[i]:i+=1;continue
  start=i
  while i<end and a[i]==b[i]:i+=1
  out.append([start,i-1])
 return out
def scan_boolean(a,b):
 z=bounds(a,b)
 if z is None:return []
 d,end=z; bits=[a[i]==b[i] for i in range(d+1,end)];edges=[i for i in range(len(bits)+1) if (bits[i-1] if i else False)!=(bits[i] if i<len(bits) else False)]
 return [[d+1+x,d+y] for x,y in zip(edges[::2],edges[1::2])]
def intervals(p,fn):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=p['S'][i],p['S'][j];z=bounds(a,b)
  for start,end in fn(a,b):out.append({'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p.get('book'),'pair':[i,j],'fork':z[0],'start':start,'end':end,'length':end-start+1})
 return out
def engine(k,source,inverse=False,mutant=None):
 n=len(k['deck']); A=len(k['read']); D=k['deck'][:]; loc=[0]*n
 for i,x in enumerate(D):loc[x]=i
 q=[None]*k['d']; h=[]; last=None; out=[]
 for a in source:
  if inverse:D=[0]*n;[(D.__setitem__(s,label)) for label,s in enumerate(loc)]
  shift=0 if k['kind']=='K0' else sum(h) if k['kind']=='LF4' else sum(x+1 for x in q if x is not None)
  if mutant=='history' and k['kind']=='LF4':shift=0
  sites=[2*((i+shift)%(n//2)) if k['kind']=='RAIL' else k['read'][(shift-i if k['kind']=='LF4' else shift+i)%A] for i in range(A)]
  gi=next((i for i,s in enumerate(sites) if D[s]==last),-1) if k['guard'] else -1
  eff=k['spare'] if gi==a and mutant!='guard' else sites[a]; c=D[eff]
  old=q[0] if k['d'] else a
  if mutant=='immediate' and k['d']:old=a
  move=k['S'] if old is None else k['actions'][old]
  out.append(dict(deck=D[:],queue=q[:],history=h[:],last=last,source=a,reader=sites[a],effective=eff,guard_index=gi,output=c,committed=old))
  if inverse:
   back=[0]*n
   for i,x in enumerate(move):back[x]=i
   loc=[back[x] for x in loc]
  else:D=[D[move[i]] for i in range(n)] if mutant!='composition' else [move[D[i]] for i in range(n)]
  if k['d']:q=q[1:]+[a]
  if k['kind']=='LF4':h=(h+[a])[-3:]
  last=c
 return out
def trace(p,r):
 i,j=r['pair']; l=engine(p['key'],p['pt'][i]); rr=engine(p['key'],p['pt'][j]); assert l==engine(p['key'],p['pt'][i],True) and rr==engine(p['key'],p['pt'][j],True)
 for ix,ts in ((i,l),(j,rr)):assert [z['output'] for z in ts]==p['S'][ix]
 end=min(len(l),len(rr)); ticks=[]
 for pos in range(max(0,r['start']-1),min(end,r['end']+2)):
  a,b=l[pos],rr[pos]; inv=[0]*len(a['deck'])
  for site,label in enumerate(a['deck']):inv[label]=site
  rel=[inv[x] for x in b['deck']];eq=rel[b['effective']]==a['effective'];assert eq==(a['output']==b['output'])
  ticks.append(dict(position=pos,lag=pos-r['fork'],left={k:v for k,v in a.items() if k!='deck'},right={k:v for k,v in b.items() if k!='deck'},relative=rel,fixed=[i for i,x in enumerate(rel) if i==x],return_identity=eq,deck_equal=a['deck']==b['deck'],state_equal=all(a[k]==b[k] for k in ('deck','queue','history','last'))))
 pta,ptb=p['pt'][i],p['pt'][j]; pf=next((x for x,(a,b) in enumerate(zip(pta,ptb)) if a!=b),None)
 return dict(interval=r,source_fork=pf,ticks=ticks,source_equal=[pta[x]==ptb[x] for x in range(r['start'],r['end']+1)],after=[dict(position=x,deck_equal=l[x]['deck']==rr[x]['deck'],state_equal=all(l[x][k]==rr[x][k] for k in ('deck','queue','history','last'))) for x in range(r['end']+1,end)])
def controls():
 fixtures=[]
 for n in (12,13,14):fixtures.append(([0]*90,[0,1,1]+[0]*n+[1]*(87-n),[[3,2+n]]))
 fixtures += [([0]*80,[0,1]+[0]*64+[1]*14,[[2,65]]),([0]*80,[0,1]+[1]*63+[0]*15,[[65,65]]),([0]*9,[0,1,1,0,0,0,0,0,0,0],[[3,8]]),([0]*10,[0]*9,[]),([0]*10,[0,1]+[1]*8,[]),([0]*10,[1]*10,[]),([0]*20,[0,1,0,0,1,0,0,0,1]+[1]*11,[[2,3],[5,7]])]
 for a,b,e in fixtures:assert scan_loop(a,b)==scan_boolean(a,b)==e,(a,b,e,scan_loop(a,b))
 # Independent pair windows must not be concatenated.
 assert sum(y-x+1>=13 for a,b in [([0]*8,[0,1]+[0]*6),([0]*9,[0,1]+[0]*7)] for x,y in scan_loop(a,b))==0
 # Small machines: pre-emission deck and complete state are distinct; equal labels need not share a site.
 k=dict(deck=[0,1,2,3,4],read=[0,2],d=1,kind='RAIL',guard=False,spare=4,S=[1,2,3,4,0],actions=[[1,2,3,4,0],[1,2,3,4,0]])
 a=engine(k,[0,0]); b=engine(k,[1,0]);assert a[1]['deck']==b[1]['deck'] and a[1]['queue']!=b[1]['queue']
 k2={**k,'deck':[2,1,0,3,4]};assert engine(k,[0])[0]['output']==engine(k2,[1])[0]['output'] and engine(k,[0])[0]['effective']!=engine(k2,[1])[0]['effective']
 for source in ([0,1,0,1,1,0],[1,0,1,1,0]):assert engine(k,source)==engine(k,source,True)
 # Real serialized consumer exercises actual branches and a late-role planted event.
 p={'trial':1,'id':'X','language':'en','book':'toy','S':[[0]*30 for _ in range(9)]};p['S'][8]=[0,1,1]+[0]*13+[1]*14
 events=intervals(p,scan_loop);assert intervals(p,scan_boolean)==events and sum(r['length']>=13 for r in events)==8 and any(r['pair']==[7,8] for r in events)
 return {'fixtures':len(fixtures),'late_role_intervals':8,'tiny_independent_state_replays':2,'status':'PASS','limitations':'Full consumer rehearsal, physical timing and mutation controls still required.'}
if __name__=='__main__':
 stage=sys.argv[1];stamp(stage+'_start')
 if stage=='controls':save(D/'CONTROLS.json',controls())
 stamp(stage+'_end');print(stage,'done')
