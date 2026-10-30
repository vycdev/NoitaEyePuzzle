"""Second graph and lag route using explicit cells and a stack."""
import collections,itertools
STANDARDS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def audit(S,H):
 edges=[]; at=collections.defaultdict(list);off=collections.defaultdict(set)
 for idx,h in enumerate(H):
  f=dict(h['arrows']);inv={v:k for k,v in f.items()};off[(h['i'],h['j'])].add(h['offset'])
  for u,v,l,r,d,m,num in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,idx*2),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],inv,idx*2+1)]:
   z={'u':u,'v':v,'l':l,'r':r,'d':d,'m':m,'id':num};edges.append(z);at[u].append(z)
 nc=0
 for a,b in itertools.combinations(H,2):
  if (a['i'],a['j'],a['start'],a['other_start'],a['length']) in STANDARDS and (b['i'],b['j'],b['start'],b['other_start'],b['length']) in STANDARDS:continue
  f=dict(a['arrows']);g=dict(b['arrows'])
  for x in range(83):
   if x in f and x in g and f[x] in g and g[x] in f and f[g[x]]!=g[f[x]]:nc+=1
 support=bad=0
 for a in edges:
  for b in at[a['v']]:
   if b['v']==a['u']:continue
   for c in at[b['v']]:
    if c['v']!=a['u'] or a['d']+b['d']+c['d']!=0:continue
    labels={S[a['u']][i] for i in range(a['l'],a['r']) if b['l']<=i+a['d']<b['r'] and c['l']<=i+a['d']+b['d']<c['r']}
    errors=sum(c['m'][b['m'][a['m'][x]]]!=x for x in labels);bad+=errors
    if errors==0:support=max(support,len(labels))
 closures=0
 for root in range(len(S)):
  for start in at[root]:
   if start['v']<=root:continue
   todo=[(start,{root,start['v']},start['d'],start['l'],start['r'],1)]
   while todo and closures<69:
    prev,seen,offset,lo,hi,depth=todo.pop()
    for e in reversed(at[prev['v']]):
     if closures>=69:break
     if e['id']==(prev['id']^1):continue
     left=max(lo,e['l']-offset);right=min(hi,e['r']-offset)
     if left>=right:continue
     if e['v']==root:
      if depth<8 and offset+e['d']==0 and start['id']<(e['id']^1):closures+=1
     elif depth<7 and e['v']>root and e['v'] not in seen:todo.append((e,seen|{e['v']},offset+e['d'],left,right,depth+1))
   if closures>=69:break
  if closures>=69:break
 return {'passages':len(H),'extras':sum((x['i'],x['j'],x['start'],x['other_start'],x['length']) not in STANDARDS for x in H),'closures':closures,'closure_status':'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':support,'triangle_failures':bad,'max_offsets':max([len(v) for v in off.values()],default=0)}
