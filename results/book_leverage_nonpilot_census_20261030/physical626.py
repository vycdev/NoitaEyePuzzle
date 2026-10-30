def inverse(p):
 q=[None]*len(p)
 for i,v in enumerate(p):q[v]=i
 assert all(x is not None for x in q)
 return q
def codec(k,seq,decode=False):
 n=len(k['deck']);pos=inverse(k['deck']);inv=[inverse(x) for x in k['actions']];si=inverse(k['S']);hist=[];last=None;d=k.get('d',0);queue=[None]*d;out=[]
 kind=k.get('kind',k.get('id'));guard=k.get('guard',True);spare=k.get('spare',next(i for i in range(n) if i not in k['read']));A=len(k['read'])
 for x in seq:
  shift=sum(hist) if kind in ('LF4','TC6') else sum(v+1 for v in queue if v is not None) if kind=='QT' else 0
  sites=[k['read'][(shift-a if kind in ('LF4','TC6') else a+shift)%A] for a in range(A)]
  if guard and last is not None:sites=[spare if pos[last]==p else p for p in sites]
  if decode:a=sites.index(pos[x]);c=x;out.append(a)
  else:a=x;c=pos.index(sites[a]);out.append(c)
  old=queue.pop(0) if d else a;change=si if old is None else inv[old];pos=[change[p] for p in pos]
  if d:queue.append(a)
  if kind in ('LF4','TC6'):hist=(hist+[a])[-3:]
  last=c
 return out
def verify(packet):
 for p,s in zip(packet['pt'],packet['S']):assert codec(packet['key'],p)==s and codec(packet['key'],s,True)==p
 return sum(map(len,packet['pt']))
