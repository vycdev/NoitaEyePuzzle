import math

def mismatch(a,b,path=''):
 if isinstance(a,dict) and isinstance(b,dict):return [z for k in a.keys()&b.keys() for z in mismatch(a[k],b[k],path+'/'+str(k))]
 if isinstance(a,list) and isinstance(b,list):return [path+': length'] if len(a)!=len(b) else [z for i,(x,y) in enumerate(zip(a,b)) for z in mismatch(x,y,path+'/'+str(i))]
 if isinstance(a,bool) or isinstance(b,bool):return [] if a is b else [path]
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):
  return [] if (math.isinf(a) and a==b) or abs(a-b)<=1e-9 else [path]
 return [] if a==b else [path]
def verify_row(packet,detected,computed,original):
 return mismatch(detected,packet['H'],'H')+mismatch(computed,original,'score')
def verify_cohort(actual,expected):return mismatch(actual,expected,'cohort')
def finalize(missing,discrepancy):return 'INCOMPLETE' if missing else 'DISCREPANCY' if discrepancy else 'PASS'
