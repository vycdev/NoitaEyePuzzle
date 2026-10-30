"""Step506 fixed fresh finite carriers; frozen before enumeration."""
def h(i,j,a,b,n): return dict(i=i,j=j,start=a,other_start=b,length=n)
def menu():
 specs=[
 ('N3_unequal',3,[[1,0,1,2]]*3,[-1]*3,[h(0,1,0,0,1)]),
 ('N3_zero',3,[[1,0,1]]*3,[-1]*3,[h(0,1,0,0,1)]),
 ('N4_disconnected',4,[[0,1,0,1],[0,2,0,2],[2,1,2,1]],[-1]*3,[h(0,2,2,1,1),h(0,1,0,3,1)]),
 ('N4_empty',4,[[1,0,1,2]]*2,[-1]*2,[]),
 ('N5_fixed',5,[[0,2,1,0,3]]*2,[0]*2,[h(0,1,0,0,2)]),
 ('N5_boundary',5,[[2,0,2,1]]*2,[0,-1],[h(0,1,2,2,1)]),
 ('N6_unequal_lifts',6,[[2,1,2,0]]*2,[-1]*2,[h(0,1,0,0,1)]),
 ('N6_overlap',6,[[0,2,1,0,3,4]]*3,[0]*3,[h(0,1,1,1,3),h(1,2,2,2,3)])]
 return [dict(name=a,N=n,S=s,OPEN=o,H=hs,trial=506200000+k) for k,(a,n,s,o,hs) in enumerate(specs)]
