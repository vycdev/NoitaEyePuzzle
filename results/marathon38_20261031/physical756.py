"""Independent label-location replay; never imports the JavaScript encoder."""
from common756 import *
from physical747 import verify as old_verify,codec as old_codec,auxiliary,null_verify as old_null

def inverse(p):
 assert sorted(p)==list(range(len(p)));q=[0]*len(p)
 for i,v in enumerate(p):q[v]=i
 return q

def compose(p,q):return[p[x]for x in q]
def codec(k,values,decode=False):
 if k['kind']!='OWN756':return dict(out=auxiliary(k,values,decode))if k['kind']in('CAGE','CONTENT_BATCH')else old_codec(k,values,decode)
 n=k['n'];A0=k['A'];I=list(range(n));pos=inverse(k['deck']);h=[-1]*3;phase=0;last=None;out=[];guards=selected=0
 def p(a):return I if a<0 else k['P'][a]
 def comm(p,q):return compose(inverse(p),compose(inverse(q),compose(p,q)))
 for t,v in enumerate(values):
  id=k['id'];scalar=id in('SIGNED_WALK','EDGE_RECOIL3','BIRESIDUE');r=sum(0 if a<0 else(a//2 if id in('PAIR_QUEUE','RECOIL_HOLD3')else a)+1 for a in h);extra=sum((i+1)*max(0,a)for i,a in enumerate(h))if id=='BIRESIDUE'else 0
  bank=[(phase+extra+2*a)%n if scalar else 2*((a+(0 if id=='EVENT_CLOCK3'else r))%len(k['X']))for a in range(A0)];j=bank.index(pos[last])if scalar and last is not None and pos[last]in bank else-1
  if j>=0:bank[j]=next(i for i in range(n)if i not in bank);guards+=1
  a=bank.index(pos[v])if decode else v;c=v if decode else pos.index(bank[a]);out.append(a if decode else c);selected+=a==j
  if scalar:phase=(phase+(1+k['e'][max(0,h[2])][a]if id=='EDGE_RECOIL3'else k['sign'][a]))%n
  else:
   z=p(a)
   if id in('PAIR_ACTION','PAIR_QUEUE'):z=I if h[0]<0 else p(2*(h[0]//2))
   elif id=='CONJUGATE_SAFE3':
    H=I[:]
    for pool in(k['X'],k['Y']):
     for i,x in enumerate(pool):H[x]=pool[(i+r)%len(pool)]
    z=compose(inverse(H),compose(p(a),H))
   elif id=='SLIDING_COMM3':z=comm(p(h[1]),comm(p(h[2]),p(a)))
   elif id=='LOCAL_DEFECT':
    z=I[:];m=len(k['X']);x=(a+r)%m;y=(x+1+a%5)%m;v0=k['X'][x];v1=k['X'][y];z[v0],z[v1]=z[v1],z[v0];v0=k['Y'][x%len(k['Y'])];v1=k['Y'][(y+1)%len(k['Y'])];z[v0],z[v1]=z[v1],z[v0]
   elif id=='STAGGERED_BRAID':z=compose(p(a),compose(inverse(p(h[2])),p(h[1])))
   elif id=='EVENT_CLOCK3':z=k['V'][t%3]
   iz=inverse(z);pos=[iz[(x-1)%n]for x in pos]
  h=h[1:]+[a];last=c
 return dict(out=out,guards=guards,selected_guards=selected)

def verify(p):
 if p['key']['kind']!='OWN756':return old_verify(p)
 guard=selected=0
 for text,ct in zip(p['pt'],p['S']):
  r=codec(p['key'],text);assert r['out']==ct;assert codec(p['key'],ct,True)['out']==text;assert all(a!=b for a,b in zip(ct,ct[1:]));guard+=r['guards'];selected+=r['selected_guards']
 assert(guard,selected)==(p['guards'],p['selected_guards']);return sum(map(len,p['pt']))

def verify_null(q,parent):
 if parent['key']['kind']!='OWN756':return old_null(q,parent)
 verify(parent);P0=q['null_receipt']['P'];assert sorted(P0)==list(range(83));blocks=[set()for _ in L]
 for h in parent['H']:
  for i,t in((h['i'],h['start']),(h['j'],h['other_start'])):blocks[i].update(range(t,t+h['length']))
 for i,(a,b)in enumerate(zip(parent['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b);end=max(next((t for t,(x,y)in enumerate(zip(a,c))if x!=y),min(len(a),len(c)))for j,c in enumerate(parent['S'])if j!=i)
  assert a[:end+1]==b[:end+1]and all(x!=y for x,y in zip(b,b[1:]));fixed=set(range(end+1))|blocks[i]
  for t in fixed:assert b[t]==(a[t]if t<=end else P0[a[t]])
  remain=collections.Counter(a)
  for t in fixed:remain[b[t]]-=1
  assert min(remain.values(),default=0)>=0;assert +remain==collections.Counter(b[t]for t in range(len(a))if t not in fixed)
  assert codec(parent['key'],a,True)['out']==parent['pt'][i]
 return sum(L)
