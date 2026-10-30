from engine453 import actions,check,deck_encode,location_decode
arms=['WF00','WF11','SF11']; cs=[0,1,2]+[1]*24
for arm in arms:
 p=actions(arm[:2],int(arm[2]),int(arm[3]),cs);check(p)
 assert p[0]==[(i+1)%83 for i in range(83)]
 for a in range(27): assert p[a][82]==0
 # Remove the common S and verify inverse anchor on equal SF geometry.
 if arm=='SF11':
  t=lambda a:[(x-1)%83 for x in p[a]]
  assert all(t(2)[t(1)[i]]==i for i in range(83))
  assert p[1]==p[3] and p[3]==p[4]
  assert any(p[1][p[0][i]]!=p[0][p[1][i]] for i in range(83))
 # Both rails contain moved and fixed sites; wrapped holes are included in all arms.
 for a in [1,3,9,26]:
  for rail in [0,1]:
   t=[(p[a][2*j+rail]-1)%83 for j in range(41)]
   assert any(x==2*j+rail for j,x in enumerate(t)) and any(x!=2*j+rail for j,x in enumerate(t))
 text=[[0,1,2,3,1,4,26]*12]
 c=deck_encode(text,p,17,7);assert location_decode(c,p,17,7)==text
 changed=deck_encode(text,p,18,7);assert changed!=c
print('PASS: rails, wrapped holes, half cycles, inverse anchors, same actions, noncommutation, changed key/output, physical decode')
