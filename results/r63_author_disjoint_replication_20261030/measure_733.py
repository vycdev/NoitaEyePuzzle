"""Independent finite reductions of supplied synthetic packets, step 733."""
import itertools,collections,hashlib,json
BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def lag1(S):
 hits=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(S,2):
  end=min(len(a),len(b)); cut=next((i for i in range(end) if a[i]!=b[i]),end)
  if cut in (0,end):continue
  for k in range(1,min(65,end-cut)):
   opp[k-1]+=1;hits[k-1]+=a[cut+k]==b[cut+k]
 return hits,opp

def lag2(S):
 result=[[] for k in range(64)]
 for a,b in itertools.combinations(S,2):
  first=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
  if not first:continue
  for i,(x,y) in enumerate(zip(a,b)):
   d=i-first
   if 0<d<=64:result[d-1].append(x==y)
 return [sum(x) for x in result],[len(x) for x in result]

def graph(S,H):
 arcs=[];adj=collections.defaultdict(list); maps=[]; offset=collections.defaultdict(set);standard=[]
 for i,h in enumerate(H):
  a,b=h['i'],h['j'];x,y=h['start'],h['other_start'];n=h['length'];delta=h['offset'];assert 0<=a<b<len(S) and x+n==h['end'] and y+n==h['other_end'] and y-x==delta
  f={}; inv={}
  for u,v in zip(S[a][x:x+n],S[b][y:y+n]):
   assert (u not in f or f[u]==v) and (v not in inv or inv[v]==u);f[u]=v;inv[v]=u
  assert len(S[a][x:x+n])==len(S[b][y:y+n])==n and [list(z) for z in sorted(f.items())]==h['arrows'] and h['distinct']==len(f) and h['strength']==n-len(f)
  assert h['literal_equalities']==sum(u==v for u,v in zip(S[a][x:x+n],S[b][y:y+n]))
  maps.append(f);standard.append((a,b,x,y,n) in BASE);offset[a,b].add(delta)
  for u,v,l,r,d,m,edge in [(a,b,x,x+n,delta,f,2*i),(b,a,y,y+n,-delta,inv,2*i+1)]:
   z=(u,v,l,r,d,m,edge);arcs.append(z);adj[u].append(z)
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if standard[i] and standard[j]:continue
  f,g=maps[i],maps[j]
  nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys() & g.keys() if g[x] in f and f[x] in g)
 support=conflicts=0
 for e in arcs:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    l=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);r=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]);labels=set(S[e[0]][l:r]) if l<r else set()
    bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels);conflicts+=bad
    if not bad:support=max(support,len(labels))
 count=0
 def visit(root,last,visited,shift,left,right,first,depth):
  nonlocal count
  for e in adj[last[1]]:
   if count>=69:return
   if e[6]==(last[6]^1):continue
   lo=max(left,e[2]-shift);hi=min(right,e[3]-shift)
   if lo>=hi:continue
   if e[1]==root:
    if depth<8 and not shift+e[4] and first<(e[6]^1):count+=1
   elif depth<7 and e[1]>root and e[1] not in visited:visit(root,e,visited|{e[1]},shift+e[4],lo,hi,first,depth+1)
 for root in range(len(S)):
  for e in adj[root]:
   if count<69 and e[1]>root:visit(root,e,{root,e[1]},e[4],e[2],e[3],e[6],1)
 return {'passages':len(H),'extras':sum(not v for v in standard),'closures':count,'closure_status':'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':support,'triangle_failures':conflicts,'max_offsets':max(map(len,offset.values()),default=0)}

def flags(g,h,o,doubles):
 if g['closure_status']=='UNKNOWN':return None,None
 j=all([g['passages']>=18,g['extras']>=13,g['closures']>=69,g['noncommuting']>=119,g['triangle_agreements']>=25,g['triangle_failures']==0]);a=sum(o[:4]);b=sum(o[4:8])
 c=None if not a or not b else j and doubles==0 and 45<=sum(h[:32])<=95 and 144*sum(h[:4])<=6*a and 144*sum(h[4:8])>=8*b
 return bool(j),c

def measure(p):
 h,o=lag1(p['S']);assert (h,o)==lag2(p['S']);g=graph(p['S'],p['H']);d=sum(a==b for body in p['S'] for a,b in zip(body,body[1:]));j,c=flags(g,h,o,d);s2=sum(h[:32]);return {'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'source_hash':p['source_hash'],'key_hash':p['key_hash'],'core_hash':p.get('core_hash'),'deck_hash':hashlib.sha256(json.dumps(p['key']['deck'],separators=(',',':')).encode()).hexdigest(),'J5':j,'C5':c,'S2':s2,'E8':sum(h[:8])/s2 if s2 else None,'lag_hits':h,'lag_opportunities':o,'doubles':d,**g}

def physical(p):
 k=p['key'];n=len(k['deck']);A=len(k['read']);assert n==83 and A==(27 if p['language']=='en' else 30)
 def inv(x):
  assert sorted(x)==list(range(len(x)));return sorted(range(len(x)),key=x.__getitem__)
 invdeck=inv(k['deck']); invs=inv(k['S']); invact=[inv(x) for x in k['actions']]
 for pairs,action in zip(k['tapes'],k['actions']):
  perm=list(range(n))
  for x,y in pairs:perm[x],perm[y]=perm[y],perm[x]
  assert action==[k['S'][x] for x in perm]
 def run(data,decode):
  position=invdeck[:];queue=[None]*k['d'];last=None;result=[];guards=selected=0
  for value in data:
   shift=sum(i+1 for i in queue if i is not None) if k['kind']=='RAIL' else 0
   sites=[2*((a+shift)%(n//2)) for a in range(A)] if k['kind']=='RAIL' else k['read'][:]
   if k['guard'] and last is not None and position[last] in sites:sites[sites.index(position[last])]=k['spare'];guards+=1
   letter=sites.index(position[value]) if decode else value; label=value if decode else position.index(sites[letter]); result.append(letter if decode else label);selected+=bool(k['guard'] and sites[letter]==k['spare'])
   commit=queue.pop(0) if k['d'] else letter;move=invs if commit is None else invact[commit];position=[move[x] for x in position]
   if k['d']:queue.append(letter)
   last=label
  return result,guards,selected
 guards=selected=total=0
 for a,b in zip(p['pt'],p['S']):
  e,g,s=run(a,False);d,gg,ss=run(b,True);assert e==b and d==a and (g,s)==(gg,ss);guards+=g;selected+=s;total+=len(a)
 assert total==1027 and (guards,selected)==(p['guards'],p['selected_guards']);return total

def discover(S):
 cuts=[]
 for i,a in enumerate(S):cuts.append(max([next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))) for b in S[:i]],default=0))
 H=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for offset in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-offset,0,-offset);hi=min(len(a),len(b)-offset)
   if hi-lo<24:continue
   prev=-1
   for start in range(lo,hi):
    f={};inv={};end=start;equal=0
    while end<hi:
     x,y=a[end],b[end+offset]
     if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):break
     f[x]=y;inv[y]=x;equal+=x==y;end+=1
    n=end-start
    if end!=prev and n>=24 and 4*equal<=n and n-len(f)>=3:H.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+offset,'other_end':end+offset,'offset':offset,'length':n,'strength':n-len(f),'distinct':len(f),'literal_equalities':equal,'arrows':[list(z) for z in sorted(f.items())]})
    prev=end
 return H
