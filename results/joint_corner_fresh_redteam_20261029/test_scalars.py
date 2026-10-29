import itertools,json,math
from scalars import score, onset
from fractions import Fraction
from replay229 import PATH

def main():
 with open(PATH) as f:rows=[json.loads(x) for x in itertools.islice(f,24)]
 for p in rows:
  z=score(p['S']);v=p['values']
  assert z['S2']==v['S2'] and math.isclose(float(z['b']),v['b'],abs_tol=1e-9) and math.isclose(float(z['C6']),v['C6'],abs_tol=1e-9)
 # One late return is counted in S2 and the final lag array, not E8.
 a=list(range(80));b=[0,82]+list(range(2,80)); b[25]=a[25]
 for t in range(2,80):
  if t!=25:b[t]=82
 z=score([a,b]); assert z['S2']==1 and z['lag'][23]==1 and z['E8']==0
 zero=score([[0,1]+[2]*30,[0,2]+[3]*30]);assert zero['S2']==0 and zero['E8'] is None and not zero['onset']
 b=Fraction(110904,1000);c=Fraction(325091324,10000000);e=Fraction(227,1000);eps=Fraction(1,10**12)
 assert onset(b,66,c,e)
 assert not onset(b-eps,66,c,e) and not onset(b,67,c,e) and not onset(b,66,c-eps,e) and not onset(b,66,c,e+eps) and not onset(b,0,c,None)
 print('PASS: exact decimal boundaries; 24 supplied-key rows S2/b/C6; 64 lags, late return and zero-S2 checks')
if __name__=='__main__':main()
