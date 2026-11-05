from ct1085_measure import *
from ct1085_jump import *
def exclusion(m,truth,child):
 rows=[]
 for q in range(83):
  canonct=encode(m,q,truth);f={};inv={};bad=None
  for b,(r,s)in enumerate(zip(canonct,child)):
   for t,(x,y)in enumerate(zip(r,s)):
    if x in f and f[x]!=y or y in inv and inv[y]!=x:
     bad=dict(body=b,offset=t,site=x,label=y,previous_label=f.get(x),previous_site=inv.get(y));break
    f[x]=y;inv[y]=x
   if bad:break
  if bad is None:return None
  rows.append(dict(q=q,first_bijection_conflict=bad))
 return dict(all83resets=True,conflicts=rows,scope='Exact literal encoding of the entire parent plaintext under each reset; a conflicting function or inverse value excludes every global naming.')
# Unchanged1084strict block kernel, with the new model's exact exclusion.
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
