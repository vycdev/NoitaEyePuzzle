"""Separate physical-card puzzle encrypter, copy of fpm991_physical equations.
No production action, adapter, or table imports. n is the plaintext size.
"""
def encrypt(model,word,naming,plaintext,n):
 assert sorted(naming)==list(range(83));u,v=word[:2]
 if model=='CL':
  readers=list(range(0,3*n,3));initial=naming[:];moves=[]
  for a in range(n):
   routes={};val=word[a%4]
   for group in [readers,[p for p in range(83)if p not in readers]]:
    order=sorted(range(len(group)),key=lambda i:((i+a+3*val)%5,(i+2*val+a//3)%len(group)))
    for j,i in enumerate(order):routes[group[order[(j+1+a%3)%len(group)]]]=group[i]
   # old deck at destination p takes T(p+1). Move a card from source s
   # to T^{-1}(s)-1. This walks cards rather than pulling deck entries.
   moves.append([(routes[p]-1)%83 for p in range(83)])
 else:
  readers=[2*((a+v)%n)for a in range(n)]if model.startswith('M61_')else list(range(1,n+1))
  physical=dict(zip(range(0,3*n,3),readers));remaining=iter(sorted(set(range(83))-set(readers)))
  for site in range(83):
   if site not in physical:physical[site]=next(remaining)
  initial=[physical[p]for p in naming];moves=[];bank=list(range(0,2*n,2));other=[p for p in range(83)if p not in bank]
  for a in range(n):
   b=(a+v)%n
   if model=='M63_G1':move=[(p-readers[a])%83 for p in range(83)]
   elif b==0:move=[(p-1)%83 for p in range(83)]
   elif model=='M61_A1':
    sign=1 if b%2==0 else -1;shift=2*((b+u)%(42-n))+(1 if sign==1 else 2*n-1);move=[sign*(p-shift)%83 for p in range(83)]
   else:
    inverse_rotation={}
    for group,shift in [(bank,b+u),(other,3*b+u)]:
     for i,p in enumerate(group):inverse_rotation[p]=group[(i-shift)%len(group)]
    move=[(inverse_rotation[p]-1)%83 for p in range(83)]
   assert sorted(move)==list(range(83));moves.append(move)
 ciphertext=[]
 for text in plaintext:
  positions=initial[:];output=[]
  for a in text:output.append(positions.index(readers[a]));positions=[moves[a][p]for p in positions]
  ciphertext.append(output)
 return ciphertext
def replay(model,word,naming,plaintext,ciphertext,n):
 assert encrypt(model,word,naming,plaintext,n)==ciphertext
 return sum(map(len,plaintext))
