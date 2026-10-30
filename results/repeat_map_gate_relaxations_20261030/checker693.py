"""Independent serialized summary and rendering checker for the controlled fixtures."""
import json
NAMES=['s2','early','next','passage','extra','closure','noncommuting','triangle']
def check(rows):
 n=len(rows); base=0;rel=[0]*8;one=zero=0
 def calc(r,i):return r['q'] and r['eligible'] and not any(not b for j,b in enumerate(r['bits']) if j!=i)
 for r in rows:
  a=calc(r,None);base+=a
  for i in range(8):rel[i]+=calc(r,i)
  if 'other' in r:
   b=calc(r['other'],None);one+=(not a and b);zero+=(a and not b)
 return {'n':n,'baseline':base,'relaxed':rel,'paired_01':one,'paired_10':zero}
def render(z):
 return '| n | baseline | '+' | '.join(NAMES)+' |\n|---:|---:|'+'|'.join('---:' for _ in NAMES)+'|\n| '+' | '.join(str(v) for v in [z['n'],z['baseline'],*z['relaxed']])+' |\n'
