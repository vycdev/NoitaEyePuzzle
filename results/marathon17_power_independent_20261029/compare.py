"""Compare complete six-cell canonical tables, failing closed on missing or altered fields."""
import math,json,pathlib,sys
FIELDS=['arm','n','B','e8_count','s2_count','joint_count','joint_power','lower95','mean_e8','mean_s2','s2_66_containment']
def compare(a,b):
 if len(a)!=6 or len(b)!=6:raise ValueError('missing cells')
 x={(q['n'],q['arm']):q for q in a}; y={(q['n'],q['arm']):q for q in b}
 if len(x)!=6 or x.keys()!=y.keys():raise ValueError('missing/duplicate cells')
 errors=[]
 for k in x:
  for f in FIELDS:
   if f not in x[k] or f not in y[k]:raise ValueError('missing field '+f)
   v,w=x[k][f],y[k][f]
   if isinstance(v,float):
    if not math.isclose(v,w,rel_tol=1e-13,abs_tol=1e-14):errors.append([k,f,v,w])
   elif v!=w:errors.append([k,f,v,w])
 return errors
if __name__=='__main__':
 a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]));err=compare(a,b);print(json.dumps(err,indent=2));sys.exit(bool(err))
