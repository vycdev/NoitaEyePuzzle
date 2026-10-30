from reducers642 import structure

def tri(size,conflict=False):
 s=[list(range(size)) for _ in range(9)];h=[]
 for i,j in [(0,1),(1,2),(0,2)]:
  m=list(range(size))
  if conflict and (i,j)==(0,2):m[0],m[1]=m[1],m[0]
  h.append(dict(i=i,j=j,start=0,end=size,other_start=0,other_end=size,length=size,offset=0,arrows=list(enumerate(m))))
 return structure(s,h)
a,b,c=tri(24),tri(25),tri(25,True)
assert not a['hits']['triangle_agreements'] and b['hits']['triangle_agreements'] and not c['hits']['triangle_agreements'] and c['triangle_failures']>0
print('graph support boundary and global-conflict controls PASS')
