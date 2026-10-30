"""Independent face-to-site physical machine; no JS implementation imported."""
def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q

def codec(k,seq,decode=False,start=None):
 n=len(k['deck']);A=len(k['read']);read=k['read'];spare=min(set(range(n))-set(read));invU=[inverse(u) for u in k['actions']]
 if start is None:pos=inverse(k['deck']);history=[];last=None
 else:pos=inverse(start['D']);history=start['h'][:];last=None if start['last']==-1 else start['last']
 out=[];guards=0
 for v in seq:
  offset=sum(history)%A
  sites=read[:] if k['id']=='K0' else [read[(offset-a)%A] for a in range(A)]
  effective=pos[:]
  if last is not None and effective[last] in sites:
   j=effective.index(spare);effective[j],effective[last]=effective[last],effective[j];guards+=1
  a=sites.index(effective[v]) if decode else v
  c=v if decode else effective.index(sites[a])
  assert c!=last
  out.append(a if decode else c);last=c;pos=[invU[a][site] for site in pos]
  history=(history+[a])[-3:] if k['id']!='K0' else []
 return dict(out=out,guards=guards,state=dict(D=inverse(pos),h=history,last=-1 if last is None else last))

def verify(q):
 k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
 assert len(k['read'])==len(set(k['read']))<n and all(sorted(u)==list(range(n)) for u in k['actions'])
 
 # Reconstruct pull maps independently by applying the tape to site labels.
 for a,tape in enumerate(k['tapes']):
  labels=list(range(n))
  for i,j in tape: labels[i],labels[j]=labels[j],labels[i]
  assert k['actions'][a]==[k['S'][site] for site in labels]
 chars=0
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  d=codec(k,c,True);e=codec(k,p)
  assert d['out']==p and e['out']==c and d['guards']==e['guards']==t['guards'];chars+=len(p)
 return chars
