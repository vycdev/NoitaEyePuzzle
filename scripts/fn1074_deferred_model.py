"""Eight exactly scoped, previously frozen Marathon84 puzzle recipes."""
from fn1074_common import *
MODELS=['BITRANK','BEATTY','RUNFLIP','TWOHOLE','ODDSKIP','GRAYCLOCK','WALSHSTEP','CARRY13']
COPIES=[];ALPH=ABC
def target_lcp(i,j):return fork(i,j)
def sizes(model,n=83):return(n if model=='BEATTY'else n-2 if model=='TWOHOLE'else n-1,)*2
def domain(model,n=83):return sizes(model,n)[0]**2*n
def order(model,n):
 if model=='BITRANK':return sorted(range(n-1),key=lambda j:int(f'{j:07b}'[::-1],2))
 if model=='ODDSKIP':return list(range(1,n-1,2))+list(range(0,n-1,2))
 return list(range(n-1))
def encode(model,key,text,check_inverse=False,n=83,a=27):
 u,v,q=key;out=[];collisions=0;route=order(model,n)
 for row in text:
  p=q;p2=(q+1)%n;b=26;c=0;body=[]
  for t,ch in enumerate(row):
   def one(x):
    if model=='BEATTY':
     o=(u*t+v*t//n)%n;hole=(p-o)%n;return(o+x+(x>=hole))%n
    if model=='TWOHOLE':return[j for j in range(n)if j not in[p,p2]][(x+u*t+v)%(n-2)]
    if model=='WALSHSTEP':return(p+1+(x+u*t+v*(t.bit_count()%2))%(n-1))%n
    if model=='CARRY13':return(p+1+(x+u*t+v*c)%(n-1))%n
    if model=='RUNFLIP':r=(u*t+v+(-x if b==26 else x))%(n-1)
    elif model=='GRAYCLOCK':r=(x+u*(t^(t//2))+v*t)%(n-1)
    else:r=route[(x+u*t+v)%(n-1)]
    return r+(r>=p)
   if check_inverse:collisions+=len({one(x)for x in range(a)})!=a
   y=one(ch);body.append(y);p2,p=p,y;b=ch;c=(ch+c)//13%3
  out.append(body)
 return out,collisions
def physical(model,key,text,n=83):
 u,v,q=key;out=[]
 for row in text:
  p=q;p2=(q+1)%n;previous_source=26;carry=0;body=[]
  for t,ch in enumerate(row):
   if model=='BEATTY':
    origin=(u*t+len(range(n,v*t+1,n)))%n;chart=[(origin+j)%n for j in range(n)if(origin+j)%n!=p];pos=ch
   elif model in ['WALSHSTEP','CARRY13']:
    h=u*t+v*(sum(int(x)for x in bin(t)[2:])%2 if model=='WALSHSTEP'else carry);chart=[(p+j)%n for j in range(1,n)];pos=(ch+h)%(n-1)
   else:
    chart=[j for j in range(n)if j!=p and(model!='TWOHOLE'or j!=p2)]
    if model=='RUNFLIP':pos=(u*t+v+(ch if previous_source!=26 else -ch))%(n-1)
    elif model=='GRAYCLOCK':pos=(ch+u*(t^(t//2))+v*t)%(n-1)
    else:
     pos=(ch+u*t+v)%(n-(2 if model=='TWOHOLE'else 1))
     if model=='BITRANK':
      route=sorted(range(n-1),key=lambda j:sum(((j>>bit)&1)<<(6-bit)for bit in range(7)));pos=route[pos]
     if model=='ODDSKIP':pos=([j for j in range(n-1)if j%2]+[j for j in range(n-1)if not j%2])[pos]
   y=chart[pos];body.append(y);p2,p=p,y;previous_source=ch;carry=((ch+carry)//13)%3
  out.append(body)
 return out

def literal_decode(model,key,ct,n=83,a=27):
 u,v,q=key;ans=[];route=order(model,n)
 for row in ct:
  p=q;p2=(q+1)%n;previous_source=26;carry=0;body=[]
  for t,y in enumerate(row):
   if model=='BEATTY':
    origin=(u*t+v*t//n)%n;chart=[(origin+j)%n for j in range(n)if(origin+j)%n!=p];h=0
   elif model in ['WALSHSTEP','CARRY13']:
    chart=[(p+j)%n for j in range(1,n)];h=u*t+v*(sum(map(int,bin(t)[2:]))%2 if model=='WALSHSTEP'else carry)
   else:
    chart=[j for j in range(n)if j!=p and(model!='TWOHOLE'or j!=p2)];h=u*(t^(t//2))+v*t if model=='GRAYCLOCK'else u*t+v
   if y not in chart:return None
   rank=chart.index(y)
   if model=='BEATTY':x=rank
   else:
    if model in ['BITRANK','ODDSKIP']:rank=route.index(rank)
    x=(rank-h)%len(chart)
    if model=='RUNFLIP'and previous_source==26:x=(-x)%len(chart)
   if x>=a:return None
   body.append(x);p2,p=p,y;previous_source=x;carry=(x+carry)//13%3
  ans.append(body)
 return ans

defs(ROOT/'scripts/m81_1054_model.py',{'plant'},globals())
def makeplant(model,key,book,seed):
 plain,source=plant(book,model,key,seed);ct,collisions=encode(model,key,plain,True);assert physical(model,key,plain)==ct and collisions==0
 nc=dict(i=0,s=54,j=1,u=57,n=34,unequal=sum(a!=b for a,b in zip(plain[0][54:88],plain[1][57:91])));assert nc['unequal']>0;source['deliberately_noncopied_passage']=nc;source['copy_overlay']=[];facts=structural(ct);facts['pass']=facts['lengths']and facts['forks']==36 and facts['mask49']and facts['doubles']==0 and facts['labels']==83 and facts['pearson']<=180 and facts['max_count']<=35 and source['mask_source_status']=='PASS';return plain,ct,source,facts
