"""Independent Python brute force: direct deck pull, rule specification only."""
import itertools,math
L=[98,102,117,101,136,123,118,119,113]
def keydeck(A,w,m,o):
 return [(m*p+o)%83 for j in sorted(range(6),key=lambda j:(w[j],j)) for p in range(j,83,6)]
def order(rule,n,a,w):
 x=list(range(n));z=a+w[a%6]
 if rule=='T1':return sorted(x,key=lambda i:(math.gcd(i+1,z+1),(i+w[(a+1)%6])%n,i))
 if rule=='H2':
  for _ in range(1+z%12):x=[v for p in itertools.zip_longest(x[:(n+1)//2],x[(n+1)//2:])for v in p if v is not None]
 if rule=='H3':
  for k in range(3):
   for marker,steps in [(n-2,1+(a+w[k])%3),(n-1,1+(a+w[k+3])%4)]:
    at=x.index(marker);x.remove(marker);x.insert((at+steps)%(n-1),marker)
   i,j=sorted([x.index(n-2),x.index(n-1)]);x=x[j+1:]+x[i:j+1]+x[:i]
 if rule=='B3':
  M=n+n%2;ring=list(range(1,M));r=z%(M-1);x=[0]+ring[r:]+ring[:r];x=[v for i in range(M//2)if x[i]<n and x[-1-i]<n for v in [x[i],x[-1-i]]];x+=[i for i in range(n)if i not in x]
 if rule=='L1':return sorted(x,key=lambda i:(int(f'{i^((z+w[0])%16):04b}'[::-1],2),i))
 if rule=='B2':
  x=[];seen=set()
  for j in range(n):
   i=(w[(a+1)%6]+j)%n;k=(z-i)%n
   if i!=k and not({i,k}&seen):x.extend([i,k]);seen.update([i,k])
  x+=[i for i in range(n)if i not in seen]
 return x
def pullmaps(A,rule,w):
 readers=[83*a//A for a in range(A)];supports=[readers[:14],[p for p in range(83)if p not in readers][:13]];result=[]
 for a in range(A):
  swap=list(range(83))
  for s in supports:
   q=order(rule,len(s),a,w)
   for j in [0,2,4]:i,k=s[q[j]],s[q[j+1]];swap[i],swap[k]=swap[k],swap[i]
  result.append([(p+1)%83 for p in swap])
 return result
def physical(A,rule,packet,k,decode=False,initial_deck=None):
 w,m,o=k[:6],k[6],k[7];initial=initial_deck if initial_deck is not None else keydeck(A,w,m,o);maps=pullmaps(A,rule,w);read=[83*a//A for a in range(A)];bank={p:a for a,p in enumerate(read)};allout=[];depth=[]
 for body in packet:
  deck=initial[:];text=[];out=[]
  for t,v in enumerate(body):
   shift=sum(a+1 for a in text[-3:])
   if decode:
    pos=deck.index(v)
    if pos not in bank:break
    a=(bank[pos]-shift)%A;out.append(a)
   else:a=v;out.append(deck[read[(a+shift)%A]])
   pull=list(range(1,83))+[0]if t<3 else maps[text[t-3]];deck=[deck[p]for p in pull];text.append(a)
  allout.append(out);depth.append(len(out))
 return (allout if depth==list(map(len,packet))else None,depth)
