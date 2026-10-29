"""Independent site-scatter and inverse-label replay, informed by written machine laws."""
def inverse(p):
 r=[0]*len(p)
 for i,v in enumerate(p):r[v]=i
 return r
def codec(k,src,decode):
 n=len(k['deck']);A=len(k['read']);R=k['read'];loc=inverse(k['deck']);step=[inverse(a) for a in k['actions']];spare=next(i for i in range(n) if i not in R);last=None;history=[];left=[];right=[];active=0;reg=15 if k['id']=='ME4' else 0;prev=None;held=None;out=[];guards=0
 for value in src:
  frame=list(range(n));name=k['id']
  if name in ('TB3','K0','K1W8','K2W8'):
   if name!='TB3':
    for a in history:
     for x,y in k['chart_pairs'][a]:
      for label in range(n):
       if frame[label]==x:frame[label]=y
       elif frame[label]==y:frame[label]=x
   p=[frame[x] for x in loc]
  else:
   if name=='LF4':
    t=sum(history)%A
    for a in range(A):frame[R[a]]=R[(t-a)%A]
   elif name=='GC4':
    bit=sum(k['code'][a] for a in history)%2
    for c in (0,1):
     pair=k['class_pairs'][c]
     if (bit+c)%2 and pair:
      x,y=pair;frame[x],frame[y]=frame[y],frame[x]
   else:
    if name=='AG8':tapes=[] if held is None else [held]
    elif name=='SH8':
     t=len(history)
     while t and history[t-1]==prev:t-=1
     tapes=history[:t]
    elif name=='RS8':tapes=history
    elif name=='DS8':tapes=right if active else left
    elif name in ('CT5','CY4','BP4'):tapes=[reg]
    elif name=='ME4':tapes=[i for i in range(4) if reg>>i&1]
    elif name=='MJ8':
     v=sum(1 if k['code'][a] else -1 for a in history);tapes=[0 if v>0 else 1] if v else []
    elif name=='MA8':tapes=[min(history,key=lambda a:k['rank'][a])] if history else []
    else:raise ValueError(name)
    for t in tapes:
     x,y=k['reader_pairs'][t];frame[x],frame[y]=frame[y],frame[x]
   invframe=inverse(frame);p=[invframe[x] for x in loc]
  if last is not None and p[last] in R:
   other=p.index(spare);p[last],p[other]=p[other],p[last];guards+=1
  if decode:
   c=value;a=R.index(p[c])
  else:
   a=value;c=p.index(R[a])
  assert c!=last;out.append(a if decode else c);last=c
  loc=[step[a][v] for v in loc]
  if name=='AG8' and a==prev:held=a
  if name=='CT5':reg=min(31,reg//2+k['charge'][a])
  if name=='ME4':reg=15 if a==k['mark'] else reg&k['mask'][a]
  if name=='CY4':reg=(reg+1)%4 if k['code'][a]==0 else (0 if reg==3 else reg)
  if name=='BP4':reg=((reg<<1)^k['rank'][a])&15
  if name=='DS8':
   left=(left+[a])[-4:];right=(right+[a])[-4:]
   if a==k['mark']:active=0;right=[]
   if a==k['mark2']:active=1;left=[]
  if k.get('H'):history=(history+[a])[-k['H']:]
  if name=='RS8' and a==k['mark']:history=[]
  prev=a
 return out,guards
def verify(q):
 k=q['key'];n=0
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  decoded,g=codec(k,c,True);encoded,h=codec(k,p,False);assert decoded==p and encoded==c and g==h==t['guards'];n+=len(p)
 return n
