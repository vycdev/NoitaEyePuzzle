import json,itertools,hashlib,pathlib
# Conservative motif predicate: the first two bodies contain two copies at
# offsets 4 and 5. Allow *every* position in clocks 0..5 to be overwritten,
# regardless of actual BE-child choices. This superset can prove zero only.
def certificates(bodies):
 if len(bodies)<2:raise ValueError('missing bodies')
 out=[]
 for length in (3,4):
  for a in range(len(bodies[0])-4-length+1):
   for b in range(len(bodies[1])-5-length+1):
    witness=None
    for j in range(length):
     cells=[(0,a+j),(0,a+4+j),(1,b+j),(1,b+5+j)]
     visible=[(i,k,bodies[i][k]) for i,k in cells if k>5]
     for x,y in itertools.combinations(visible,2):
      if x[2]!=y[2]:witness=[x,y];break
     if witness:break
    if witness is None:return {'zero_proved':False,'possible_placement':[length,a,b]}
    out.append({'length':length,'starts':[a,b],'mismatch':witness})
 return {'zero_proved':True,'certificates':out}

def tests():
 assert not certificates([[0]*16,[0]*16])['zero_proved']
 assert certificates([[0]*16,[1]*16])['zero_proved']
if __name__=='__main__':tests();print('positive and negative superset fixtures PASS')
