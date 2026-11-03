"""Independent literal card-position decoder and re-encryptor, no solver tables."""
def permutation(a,v,N,A):
 groups=[[3*x for x in range(A)],[x for x in range(N)if x not in {3*j for j in range(A)}]]
 tr={}
 for g in groups:
  order=sorted(range(len(g)),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%len(g)))
  for j,r in enumerate(order):tr[g[r]]=g[order[(j+1+a%3)%len(g)]]
 return[tr[(j+1)%N]for j in range(N)]
def replay(w,q,text,ct,N=83,A=27):
 assert sorted(q)==list(range(N)),'not a naming bijection'
 physical=[];decoded=[]
 for plain,body in zip(text,ct):
  pos=q[:];out=[];back=[]
  for a,y in zip(plain,body):
   p=pos[y];assert p in range(0,3*A,3),'card not at reader'
   back.append(p//3);out.append(pos.index(3*a))
   P=permutation(a,w[a%4],N,A);inv=[P.index(i)for i in range(N)]
   pos=[inv[p]for p in pos]
  assert len(plain)==len(body)
  physical.append(out);decoded.append(back)
 assert decoded==text and physical==ct,'independent physical replay failed'
 return sum(map(len,ct))
