"""Necessary crib-menu checks at cells whose LP phase ignores text/h."""
from pp1191_common import *
def public_reset_prefilter(candidate,ct,m=None):
 m=m or host('LP');forward={};inverse={};tested=[]
 for b,row in enumerate(ct):
  for t in (0,49):
   if t>=len(row) or b>=len(candidate) or t>=len(candidate[b]) or candidate[b][t]<0:continue
   a=candidate[b][t];j=0 if t==0 else (49-m['align'][b])%m['P'];x=m['maps'][b][int(t>=49)][j][a];g=row[t]
   if x in forward and forward[x]!=g or g in inverse and inverse[g]!=x:return dict(pass_prefilter=False,tested=tested,conflict=dict(body=b,cell=t,site=x,glyph=g))
   forward[x]=g;inverse[g]=x;tested.append(dict(body=b,cell=t,site=x,glyph=g))
 return dict(pass_prefilter=True,tested=tested,scope='Necessary injective naming consistency only at public phase cells0/49. Other cells need h/text; no static-clock rejection there.')
if __name__=='__main__':
 # Finite complete first-cell oracle; no Eye access.
 m=host('LP');checked=0
 for a in range(27):
  for z in range(27):
   for same in (False,True):
    r=public_reset_prefilter([[a],[z]],[[0],[0 if same else 1]],m);assert r['pass_prefilter']==((a==z)==same);checked+=1
 # Independently derive the post-reset coordinates, including body charts.
 coords=[]
 for b in range(9):
  phase=(49-ALIGN[b])%13;row=[]
  for a in range(27):
   z=independent_permutation('PROUHET13',phase,0)[pow(a+1,5,83)]
   if b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    z=(pow((z+3*b)%83,e,83)+b*b)%83
   row.append(z)
  coords.append(row)
 post=0
 for b,c in itertools.combinations(range(9),2):
  candidate=[[-1]*50 for _ in range(9)];ct=[[] for _ in range(9)];ct[b]=[0]*50;ct[c]=[0]*50
  for a in range(27):
   for z in range(27):
    candidate[b][49]=a;candidate[c][49]=z
    for same in (False,True):
     ct[c][49]=0 if same else 1;r=public_reset_prefilter(candidate,ct,m);assert r['pass_prefilter']==((coords[b][a]==coords[c][z])==same);post+=1
 write(sys.argv[1],dict(status='PASS',first_cell_cases=checked,postreset_pair_cases=post,rule='At apublic fixed clock state, coordinates and glyphs must have identical equality partitions under the shared naming. Reset is an overwrite, so cell49 is eligible when explicitly included. No static phase assumed elsewhere.'))
