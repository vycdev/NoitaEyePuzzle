import json,itertools,hashlib,pathlib
# Conservative motif predicate: the bodies at indices 1 and 2 contain two copies at
# offsets 4 and 5. Allow *every* position in clocks 0..6 to be overwritten,
# regardless of actual BE-child choices. This superset can prove zero only.
def certificates(bodies):
 if len(bodies)<3:raise ValueError('missing bodies')
 out=[]
 for length in (3,4):
  for a in range(1,len(bodies[1])-4-length+1):
   for b in range(1,len(bodies[2])-5-length+1):
    witness=None
    for j in range(length):
     cells=[(1,a+j),(1,a+4+j),(2,b+j),(2,b+5+j)]
     visible=[(i,k,bodies[i][k]) for i,k in cells if k>6]
     for x,y in itertools.combinations(visible,2):
      if x[2]!=y[2]:witness=[x,y];break
     if witness:break
    if witness is None:return {'zero_proved':False,'possible_placement':[length,a,b]}
    out.append({'length':length,'starts':[a,b],'mismatch':witness})
 return {'zero_proved':True,'certificates':out}

def tests():
 assert not certificates([[0]*16,[0]*16,[0]*16])['zero_proved']
 assert certificates([[0]*16,[0]*16,[1]*16])['zero_proved']
if __name__=='__main__':tests();print('positive and negative superset fixtures PASS')
