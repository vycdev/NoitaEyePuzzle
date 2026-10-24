"""Compiled ports of existing literal rules. Checked against historical pure cores."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'results/dictionary_key_sweep_20261023/generated/deps'))
import numpy as np
from numba import njit
K256=np.array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],np.int64)
@njit(cache=True)
def rr(x,n):return ((x>>n)|(x<<(32-n)))&0xffffffff
@njit(cache=True)
def sha256(data):
 length=len(data);size=((length+9+63)//64)*64
 buf=np.zeros(size,np.int64)
 for i in range(length):buf[i]=data[i]
 buf[length]=128
 for i in range(8):buf[size-1-i]=(length*8>>(8*i))&255
 h=np.array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],np.int64)
 w=np.zeros(64,np.int64)
 for base in range(0,size,64):
  for i in range(16):w[i]=(buf[base+4*i]<<24)|(buf[base+4*i+1]<<16)|(buf[base+4*i+2]<<8)|buf[base+4*i+3]
  for i in range(16,64):w[i]=(w[i-16]+(rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>3))+w[i-7]+(rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>10)))&0xffffffff
  a,b,c,d,e,f,g,hh=h
  for i in range(64):
   t1=(hh+(rr(e,6)^rr(e,11)^rr(e,25))+((e&f)^((~e)&g))+K256[i]+w[i])&0xffffffff
   t2=((rr(a,2)^rr(a,13)^rr(a,22))+((a&b)^(a&c)^(b&c)))&0xffffffff
   hh=g;g=f;f=e;e=(d+t1)&0xffffffff;d=c;c=b;b=a;a=(t1+t2)&0xffffffff
  vals=np.array([a,b,c,d,e,f,g,hh],np.int64)
  for i in range(8):h[i]=(h[i]+vals[i])&0xffffffff
 return h
@njit(cache=True)
def utf8(key):
 b=np.empty(len(key)*2,np.int64);n=0
 for x in key:
  if x<128:b[n]=x;n+=1
  else:b[n]=192|(x>>6);b[n+1]=128|(x&63);n+=2
 return b[:n]
@njit(cache=True)
def find(a,x):
 for i in range(len(a)):
  if a[i]==x:return i
 return -1
@njit(cache=True)
def derive(key,method):
 d=np.arange(83,dtype=np.int64)
 if method==0:
  seen=np.zeros(83,np.int64);n=0
  for x in key:
   z=x%83
   if not seen[z]:d[n]=z;n+=1;seen[z]=1
  for z in range(83):
   if not seen[z]:d[n]=z;n+=1
 else:
  for i in range(1,83):
   x=d[i];j=i-1
   while j>=0 and key[d[j]%len(key)]>key[x%len(key)]:d[j+1]=d[j];j-=1
   d[j+1]=x
 return d
@njit(cache=True)
def alphakey(key):
 out=np.arange(65,91,dtype=np.int64);n=0;seen=np.zeros(26,np.int64)
 for c in key:
  if 65<=c<=90 and not seen[c-65]:out[n]=c;n+=1;seen[c-65]=1
 for c in range(65,91):
  if not seen[c-65]:out[n]=c;n+=1
 return out
@njit(cache=True)
def ordchar(x):
 if 65<=x<=90:return x-65
 if x==197:return 26
 if x==196:return 27
 if x==214:return 28
 if x==32:return 29
 return -1
@njit(cache=True)
def alphabet(m,key,usage):
 out=np.empty(m,np.int64);n=0
 if usage==2:
  for c in key:
   x=ordchar(c)
   if x>=0 and (m==30 or x<26 or x==29) and find(out[:n],x)<0:out[n]=x;n+=1
 for x in range(30):
  if (m==30 or x<26 or x==29) and find(out[:n],x)<0:out[n]=x;n+=1
 return out
@njit(cache=True)
def cut(d,count):
 n=len(d);out=d.copy()
 for i in range(n-1):out[i]=d[(i+count)%(n-1)]
 return out
@njit(cache=True)
def solround(d):
 n=len(d)
 for card,distance in [(n-1,1),(n,2)]:
  for _ in range(distance):
   at=find(d,card);pos=1 if at==n-1 else at+1
   if pos>at:
    for j in range(at,pos):d[j]=d[j+1]
   else:
    for j in range(at,pos,-1):d[j]=d[j-1]
   d[pos]=card
 a=find(d,n-1);b=find(d,n);lo=min(a,b);hi=max(a,b)
 out=np.empty(n,np.int64);q=0
 for i in range(hi+1,n):out[q]=d[i];q+=1
 for i in range(lo,hi+1):out[q]=d[i];q+=1
 for i in range(lo):out[q]=d[i];q+=1
 return cut(out,min(out[-1],n-1))
@njit(cache=True)
def prefix(d,r):
 out=np.empty(len(d),np.int64);k=0
 for i in range(r,len(d)):out[k]=d[i];k+=1
 for i in range(r-1,-1,-2):out[k]=d[i];k+=1
 for i in range(r-2,-1,-2):out[k]=d[i];k+=1
 return out
@njit(cache=True)
def mircount(L,R,discard,rn,dn):
 v=R[rn-1];rn-=1
 for i in range(dn,0,-1):discard[i]=discard[i-1]
 discard[0]=v;dn+=1;L=np.roll(L,-((v+1)%len(L)))
 if rn==0:
  R=L.copy();L=discard.copy();rn=len(L);dn=0
  v=R[rn-1];rn-=1;discard[0]=v;dn=1;L=np.roll(L,-((v+1)%len(L)))
 return L,R,discard,rn,dn
@njit(cache=True)
def xgak_action(key,rank,sha_mode):
 out=np.arange(1,83,dtype=np.int64)
 if sha_mode:
  raw=utf8(key);digits=1 if rank<10 else 2
  msg=np.empty(len(raw)+digits+4,np.int64);msg[:len(raw)]=raw;msg[len(raw)]=0
  pos=len(raw)+1
  if rank>=10:msg[pos]=48+rank//10;pos+=1
  msg[pos]=48+rank%10;pos+=1;msg[pos]=0;pos+=1
  hs=np.zeros((83,8),np.int64)
  for i in range(1,83):
   end=pos
   if i>=10:msg[end]=48+i//10;end+=1
   msg[end]=48+i%10;end+=1;hs[i]=sha256(msg[:end])
  for j in range(1,82):
   x=out[j];k=j-1
   while k>=0:
    cmp=0
    for q in range(8):
     if hs[out[k],q]>hs[x,q]:cmp=1;break
     if hs[out[k],q]<hs[x,q]:cmp=-1;break
    if cmp<=0:break
    out[k+1]=out[k];k-=1
   out[k+1]=x
 else:
  for j in range(1,82):
   x=out[j];k=j-1
   while k>=0 and key[(out[k]-1+rank)%len(key)]>key[(x-1+rank)%len(key)]:out[k+1]=out[k];k-=1
   out[k+1]=x
 return out
@njit(cache=True)
def shuffle_power(kind,e):
 p=np.arange(83,dtype=np.int64)
 for j in range(41):
  if kind==0:p[1+2*j]=1+j;p[2+2*j]=42+j
  elif kind==1:p[1+2*j]=42+j;p[2+2*j]=1+j
  else:p[1+2*j]=41-j;p[2+2*j]=42+j
 out=np.arange(83,dtype=np.int64)
 for _ in range(e):out=out[p]
 return out

# cfg = [op,deck,palette,x,y,z,m,usage]. For historical13 see adapter.
# Every returned token is in the intended alphabet or -1 (UNKNOWN).
@njit(cache=True)
def initialize(original,cfg,length):
 op,dm,pal,x,y,z,m,usage=cfg
 key=alphakey(original) if usage==1 else original
 A=alphabet(m,original,usage)
 D=derive(key,dm);sigma=derive(key,0);inv=np.empty(83,np.int64)
 for j in range(83):inv[sigma[j]]=j
 RANK=np.empty(m,np.int64)
 for j in range(m):RANK[j]=1+j if pal==0 else 1+81*j//(m-1)
 if op==20:
  RANK=np.array(list(range(1,16))+list(range(68,83)),np.int64)
 if op==22:RANK=xgak_action(key,0,False)[:m]
 L=np.arange(83,dtype=np.int64);R=L.copy();discard=L.copy();rn=0;dn=0;marker=0;n=82;cols=41;rows=2
 bank=np.zeros((3,83),np.int64);classes=np.zeros(m,np.int64)
 stream=np.zeros(max(5,length),np.int64)
 masks=np.zeros(len(key),np.int64)
 rho=np.arange(83,dtype=np.int64)
 # Support restrictions are outcomes of unchanged key constructors.
 if op in (6,7):
  for c in key:
   if find(A,ordchar(c))<0:return key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,False
 if op==7 and len(set(key))<5:return key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,False
 if op in (9,10,11) or (op==8 and x==0) or (op==4 and x==0):
  for c in key:
   if c<65 or c>90:return key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,False
 if op==0 or op==20 or op==22:
  sigma=D.copy()
  for j in range(83):inv[sigma[j]]=j
 if op==3 or op==23:
  L=derive(key,x);R=derive(key,y)
 if op==4:
  L=np.arange(1,84,dtype=np.int64) if x==0 else sigma+1
  if x==0:
   for c in key:L=solround(L);L=cut(L,c-64)
 if op in (5,6,7):
  n=m if x==0 else 82
  if op==5:
   if n==27:rows=3;cols=9
   elif n==30:rows=5;cols=6
   else:rows=2;cols=41
  if y==0:
   sigma=np.arange(83,dtype=np.int64);inv=sigma.copy()
  symbols=np.empty(n,np.int64)
  for j in range(m):symbols[j]=A[j]
  for j in range(m,n):symbols[j]=100+j
  order=np.empty(n,np.int64);count=0
  for c in key:
   val=find(symbols,ordchar(c))
   if val>=0 and find(order[:count],val)<0:order[count]=val;count+=1
  unique=count
  for j in range(n):
   if find(order[:count],j)<0:order[count]=j;count+=1
  L=order.copy();R=np.arange(n,dtype=np.int64);discard=R.copy();rn=n;dn=0
  if op==6:
   L=np.arange(n,dtype=np.int64)
   for c in key:
    L,R,discard,rn,dn=mircount(L,R,discard,rn,dn);r=find(L,find(symbols,ordchar(c)))+1;L=prefix(L,r)
   old=L.copy();L=np.concatenate((discard[:dn],R[:rn]));R=old;rn=n;dn=0
   for _ in range(n):
    v=R[rn-1];rn-=1
    for j in range(dn,0,-1):discard[j]=discard[j-1]
    discard[0]=v;dn+=1;L=prefix(L,find(L,v)+1)
   R=L.copy();L=discard.copy();rn=n;dn=0
  if op==7:
   colorder=np.arange(unique,dtype=np.int64)
   for j in range(1,unique):
    v=colorder[j];k=j-1
    # Sort by original Unicode, not intended alphabet position.
    oc=key[0]
    while k>=0:
     av=symbols[order[colorder[k]]];bv=symbols[order[v]]
     aa=32 if av==29 else 197 if av==26 else 196 if av==27 else 214 if av==28 else 65+av
     bb=32 if bv==29 else 197 if bv==26 else 196 if bv==27 else 214 if bv==28 else 65+bv
     if aa<=bb:break
     colorder[k+1]=colorder[k];k-=1
    colorder[k+1]=v
   L=np.empty(n,np.int64);k=0
   for col in colorder:
    for j in range(col,n,unique):L[k]=order[j];k+=1
   for j in range(5):stream[j]=(find(colorder,j)+1)%10
   for j in range(5,len(stream)):stream[j]=(stream[j-5]+stream[j-4])%10
 if op==8:
  head=alphakey(original)[:10];red=head[3:];groups=np.zeros(40,np.int64)
  allcodes=np.array(list(range(65,91))+list(range(48,58))+[32,197,196,214],np.int64)
  sums=np.zeros(3,np.int64)
  for c in allcodes:
   g=0 if find(red,c)>=0 else 1 if 65<=c<=81 and not (z==1 and c==81) else 2
   sums[g]+=c
  for j in range(m):
   ch=32 if A[j]==29 else 197 if A[j]==26 else 196 if A[j]==27 else 214 if A[j]==28 else A[j]+65
   classes[j]=0 if find(red,ch)>=0 else 1 if 65<=ch<=81 and not (z==1 and ch==81) else 2
  total=sum(key)-64*len(key)
  for g in range(3):
   if x==0:p=shuffle_power(g,1+(total+sums[g])%82)
   else:
    p=np.arange(83,dtype=np.int64)
    for j in range(1,83):
     v=p[j];k=j-1
     while k>=0 and key[(p[k]+g)%len(key)]>key[(v+g)%len(key)]:p[k+1]=p[k];k-=1
     p[k+1]=v
   bank[g]=np.roll(p,-g-1)
 if op in (9,10,11):
  if x==1:bank[0]=shuffle_power(op-9,sum(key)-64*len(key))
 if op==13:
  for j in range(len(key)):masks[j]=find(A,ordchar(key[j])) if find(A,ordchar(key[j]))>=0 else key[j]%82
 if op==14:bank[0]=np.concatenate((np.array([0],np.int64),xgak_action(key,0,False)))
 if op==16:
  bs=utf8(key);D=np.arange(83,dtype=np.int64);jj=0
  for j in range(83):jj=(jj+D[j]+bs[j%len(bs)])%83;D[j],D[jj]=D[jj],D[j]
  rn=0
 if op==17:
  # Historical rank-mask carrier82: intended small inventory, other slots reserved.
  for j in range(len(key)):masks[j]=find(A,ordchar(key[j])) if find(A,ordchar(key[j]))>=0 else key[j]%82
 if op==21:
  other=derive(key,1-dm);rho=np.empty(83,np.int64)
  for j in range(83):rho[other[j]]=j
  forbidden=np.zeros(83,np.int64)
  for c in range(83):forbidden[(find(D,c)-rho[c])%83]=1
  k=0
  for q in range(83):
   if not forbidden[q] and k<m:RANK[k]=q;k+=1
  if k<m:return key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,False
  sigma=D.copy()
  for j in range(83):inv[sigma[j]]=j
 return key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,True

@njit(cache=True)
def crypt_state(data,previous,cfg,prepared,decrypt=True,stop_invalid=False):
 op,dm,pal,x,y,z,m,usage=cfg
 key,A,D,sigma,inv,RANK,L,R,discard,rn,dn,marker,n,cols,rows,bank,classes,stream,masks,rho,supported=prepared
 rawout=np.full(len(data),-1,np.int64)
 if not supported:return rawout,False
 D=D.copy();L=L.copy();R=R.copy();discard=discard.copy()
 prev=find(D,previous);prevlabel=previous;halt=False
 for t in range(len(data)):
  if halt:continue
  value=data[t];token=-1;rank=0
  if op in (0,20,22,21):
   if decrypt:
    now=inv[value];rank=(x*(now-prev))%83 if op in (0,20) else (now-rho[prevlabel])%83 if op==21 else (now-prev)%83
    token=find(RANK,rank);prev=now;prevlabel=value
   else:
    rank=RANK[value];prev=(prev+x*rank)%83 if op in (0,20) else (rho[prevlabel]+rank)%83 if op==21 else (prev+rank)%83
    rawout[t]=sigma[prev];prevlabel=rawout[t];continue
  elif op==4:
   for attempt in range(1000):
    L=solround(L);k=min(L[min(L[0],82)],82)
    if k<=81:break
   if k>81:return rawout,False
   if decrypt:
    now=inv[value]
    if y==1:q=(now-inv[prevlabel])%83;token=(q-1-k)%82 if q else -1;prevlabel=value
    else:token=(now-k)%82 if now!=82 else -1
   else:
    if y==1:prevlabel=sigma[(inv[prevlabel]+1+(value+k)%82)%83];rawout[t]=prevlabel
    else:rawout[t]=sigma[(value+k)%82]
    continue
  elif op in (5,6,7,13):
   if decrypt:
    q=(inv[value]-inv[prevlabel])%83;prevlabel=value;inner=q-1
    if q==0 or q>n:
     token=-1
     if op!=7:halt=True
    elif op==5:
     dr=L[marker]//cols;dc=L[marker]%cols;at=find(L,inner);cr=at//cols;cc=at%cols;pr=(cr-dr)%rows;pc=(cc-dc)%cols;token=L[pr*cols+pc]
    elif op==6:
     L,R,discard,rn,dn=mircount(L,R,discard,rn,dn);token=L[inner];L=prefix(L,q)
    elif op==7:token=(find(L,inner)-stream[t])%n
    else:
     k=masks[t] if t<len(key) else rawout[t-len(key)];token=(inner-k)%82 if k>=0 else -1
   else:
    token=value
    if op==5:
     dr=L[marker]//cols;dc=L[marker]%cols;at=find(L,token);pr=at//cols;pc=at%cols;cr=(pr+dr)%rows;cc=(pc+dc)%cols;inner=L[cr*cols+cc]
    elif op==6:
     L,R,discard,rn,dn=mircount(L,R,discard,rn,dn);inner=find(L,token);L=prefix(L,inner+1)
    elif op==7:inner=L[(token+stream[t])%n]
    else:k=masks[t] if t<len(key) else data[t-len(key)];inner=(token+k)%82
    rawout[t]=sigma[(inv[prevlabel]+inner+1)%83];prevlabel=rawout[t]
   if op==5 and not halt:
    mr=marker//cols;mc=marker%cols
    old=L.copy()
    for j in range(cols):L[pr*cols+j]=old[pr*cols+(j-1)%cols]
    if cr==pr:cc=(cc+1)%cols
    if mr==pr:mc=(mc+1)%cols
    old=L.copy()
    for j in range(rows):L[j*cols+cc]=old[((j-1)%rows)*cols+cc]
    if mc==cc:mr=(mr+1)%rows
    marker=((mr+inner//cols)%rows)*cols+(mc+inner%cols)%cols
   if not decrypt:continue
  elif op==3 or op==23:
   if op==23:
    at=find(R,82);R[0],R[at]=R[at],R[0]
   if decrypt:rank=find(L,value);token=find(RANK,R[rank]) if op==3 else R[rank]
   else:rank=find(R,RANK[value]) if op==3 else find(R,value);rawout[t]=L[rank]
   L=np.roll(L,-rank);v=L[1]
   for j in range(1,z):L[j]=L[j+1]
   L[z]=v
   R=np.roll(R,-(rank+1));v=R[2]
   for j in range(2,z):R[j]=R[j+1]
   R[z]=v
   if not decrypt:continue
  else:
   if op==16:
    bs=utf8(key);j=1+t%82;rn=(rn+j+bs[t%len(bs)])%82;k=1+rn;D[j],D[k]=D[k],D[j]
   rank=find(D,value) if decrypt else RANK[value]
   plainrank=82-rank if op==1 and x==82 else rank
   if not decrypt and op==1 and x==82:rank=82-rank
   if op==17:
    if decrypt:token=(plainrank-1-masks[t%len(key)]-x*t)%82 if plainrank else -1
    else:rank=1+(value+masks[t%len(key)]+x*t)%82
   else:token=find(RANK,plainrank)
   if decrypt and stop_invalid and (token<0 or token>=m):rawout[t]=-1;break
   if not decrypt:rawout[t]=D[rank]
   if op==1 or op==17:
    v=D[rank]
    if x==82 and op==1:
     for j in range(rank,82):D[j]=D[j+1]
     D[82]=v
    else:
     for j in range(rank,0,-1):D[j]=D[j-1]
     D[0]=v
   elif op==2:
    q=xgak_action(key,rank,x==1);D[0],D[rank]=D[rank],D[0];D=np.concatenate((D[:1],D[q]))
   elif op==12:
    nxt=D.copy();nxt[0]=D[rank]
    for j in range(1,83):nxt[j]=D[(rank+powinv(j))%83]
    D=nxt
   elif op==8:
    if token<0:halt=True
    else:D=D[bank[classes[token]]]
   elif op in (9,10,11):
    D[0],D[rank]=D[rank],D[0];q=bank[0] if x==1 else shuffle_power(op-9,key[t%len(key)]-64);D=D[q]
   elif op==14:D[0],D[rank]=D[rank],D[0];D=D[bank[0]]
   elif op==15:D[:rank+1]=D[:rank+1][::-1]
   elif op==16:D[0],D[rank]=D[rank],D[0]
   if not decrypt:continue
  if token<0 or token>=m:
   rawout[t]=-1
   if stop_invalid:break
  else:rawout[t]=token
 return rawout,True
@njit(cache=True)
def crypt(data,previous,original,cfg,decrypt=True,stop_invalid=False):
 return crypt_state(data,previous,cfg,initialize(original,cfg,len(data)),decrypt,stop_invalid)

@njit(cache=True)
def powinv(j):
 for i in range(1,83):
  if i*j%83==1:return i
 return 0
