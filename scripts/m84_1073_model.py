"""Clocked deleted-symbol puzzle charts. All key fields are unknown."""
from m84_1073_common import *
MODELS=['RANK7','ROTATE7','FOLD11','WEAVE3']
def sizes(model,n=83):return (n,n)if model=='ROTATE7'else(n-1,n-1)
def domain(model,n=83):
 u,v=sizes(model,n);return u*v*n
def emit(model,key,t,p,a,n=83):
 u,v,q=key;b=n-1
 if model=='ROTATE7':
  o=(u*t+v*(t//7))%n;hole=(p-o)%n;return(o+a+(a>=hole))%n
 h=(u*t+v*(t//(11 if model=='FOLD11'else 3 if model=='WEAVE3'else 7)))%b;r=(a+h)%b
 if model=='FOLD11':
  cut=(b+1)//2;r=r if r<cut else b+cut-1-r
 if model=='WEAVE3':r=sorted(range(b),key=lambda x:(x%3,x//3))[r]
 return r+(r>=p)
def encode(model,key,plain,check_inverse=False,n=83,a=27):
 ct=[];collisions=0
 for row in plain:
  p=key[2];out=[]
  for t,ch in enumerate(row):
   if check_inverse:collisions+=len({emit(model,key,t,p,x,n)for x in range(a)})!=a
   z=emit(model,key,t,p,ch,n);out.append(z);p=z
  ct.append(out)
 return ct,collisions
def physical(model,key,plain,n=83):
 """Independent literal removed-list encoder, sharing no emission arithmetic."""
 ans=[];u,v,q=key
 for row in plain:
  previous=q;body=[]
  for clock,ch in enumerate(row):
   if model=='ROTATE7':
    origin=(u*clock+v*len(range(7,clock+1,7)))%n
    chart=[(origin+j)%n for j in range(n)if(origin+j)%n!=previous];index=ch
   else:
    chart=[j for j in range(n)if j!=previous];block=11 if model=='FOLD11'else 3 if model=='WEAVE3'else 7
    index=(ch+u*clock+v*len(range(block,clock+1,block)))%(n-1)
    if model=='FOLD11':
     ranks=list(range((n)//2))+list(reversed(range(n//2,n-1)));index=ranks[index]
    elif model=='WEAVE3':
     ranks=[j for rem in range(3)for j in range(rem,n-1,3)];index=ranks[index]
   z=chart[index];body.append(z);previous=z
  ans.append(body)
 return ans
def literal_decode(model,key,ct,n=83,a=27):
 out=[];u,v,q=key
 for row in ct:
  previous=q;body=[]
  for t,y in enumerate(row):
   # Build the literal forward survivor chart once, independent of emit().
   if model=='ROTATE7':
    origin=(u*t+v*len(range(7,t+1,7)))%n
    chart=[(origin+j)%n for j in range(n)if(origin+j)%n!=previous];indices=list(range(a))
   else:
    chart=[j for j in range(n)if j!=previous];block=11 if model=='FOLD11'else 3 if model=='WEAVE3'else 7
    indices=[(x+u*t+v*len(range(block,t+1,block)))%(n-1)for x in range(a)]
    if model=='FOLD11':
     order=list(range(n//2))+list(reversed(range(n//2,n-1)));indices=[order[x]for x in indices]
    elif model=='WEAVE3':
     order=[j for rem in range(3)for j in range(rem,n-1,3)];indices=[order[x]for x in indices]
   choices=[x for x,index in enumerate(indices)if chart[index]==y]
   if len(choices)!=1:return None
   body.append(choices[0]);previous=y
  out.append(body)
 return out
