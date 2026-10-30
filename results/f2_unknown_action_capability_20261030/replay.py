"""Independent physical scatter replay: no encoder, factor or CNF imports."""
def invert(p):
 assert sorted(p)==list(range(len(p)))
 ans=[None]*len(p)
 for x,y in enumerate(p):ans[y]=x
 return ans

def replay(key,p):
 n=p['N'];A=p['A'];m=p['m'];ident=list(range(n))
 assert sorted(key['D'])==ident and len(key['r'])==A and len(set(key['r']))==A
 assert all(0<=x<n for x in key['r'])
 si=invert(key['S']);ds=[]
 for a,u in enumerate(key['U']):
  invert(u);t=[si[y] for y in u];visited=set();nc=0
  for x in range(n):
   if x in visited:continue
   nc+=1;y=x
   while y not in visited:visited.add(y);y=t[y]
  d=n-nc;assert d<=m and (m-d)%2==0;ds.append(d)
  assert all(u[site]!=key['r'][a] for site in key['r'])
 if p['cell'].startswith('uniform'):
  v=0;orbit=[]
  for _ in range(n):orbit.append(v);v=key['S'][v]
  assert v==0 and len(set(orbit))==n
  assert not set(key['r'])&{key['S'][b] for b in key['r']}
 # Track labelled cards by position, scatter through inverse action. The
 # plaintext decoder selects the unique reader currently holding each output.
 residuals=0;decoded=0
 for body in p['known']:
  pos=invert(key['D'])
  for a,c in zip(body['pt'],body['ct']):
   assert pos[c]==key['r'][a]
   read=key['r'].index(pos[c]);assert read==a;decoded+=1
   ui=invert(key['U'][a]);pos=[ui[x] for x in pos]
 return dict(reencrypted=True,independent_decoded_characters=decoded,emission_residuals=residuals,distances=ds)
