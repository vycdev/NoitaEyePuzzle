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

# A second framing implementation: direct full-deck pulls (not location maps).
def framed(packet,k,rule,v,advance,decrypt=False):
 from frame950_common import segments,unsegments
 initial=keydeck(27,k[:6],k[6],k[7]);maps=pullmaps(27,rule,k[:6]);read=[83*a//27 for a in range(27)];bank={p:a for a,p in enumerate(read)};results=[];depth=[]
 for b,body in enumerate(segments(packet,v)):
  d=advance[b];deck=initial[d:]+initial[:d];pt=[];out=[]
  for c in body:
   shift=sum(x+1 for x in pt[-3:])
   if decrypt:
    p=deck.index(c)
    if p not in bank:break
    a=(bank[p]-shift)%27;out.append(a)
   else:a=c;out.append(deck[read[(a+shift)%27]])
   pull=list(range(1,83))+[0]if len(pt)<3 else maps[pt[-3]]
   deck=[deck[p]for p in pull];pt.append(a)
  results.append(out);depth.append(len(out))
 return(unsegments(results,v)if depth==list(map(len,segments(packet,v)))else None,depth)
