#!/Users/vycdev/eyeloop/venv/bin/python
"""Isolated fork and covariance preflight; entirely synthetic."""
import datetime,json,pathlib
from audit import transducer

def permutation_step(d, shift, tape):
 z=list(range(83))
 for a,b in tape:z[a],z[b]=z[b],z[a]
 return [(z[i]+shift)%83 for i in range(83)]
results=[]
for delay in range(1,6):
 r=2*((1+2*delay)%41);r2=(r+2)%82
 pull=[(i+1)%83 for i in range(83)]
 action=permutation_step(83,1,[(r,r2)])
 k=dict(deck=list(range(83)),actions=[action,pull],S=pull,d=delay,kind='RAIL',read=[0,1],guard=False,spare=82)
 # Only two letters are needed; sites are the standard rail, indexed by letter.
 left=transducer(k,[0]+[1]*(delay+1))[0];right=transducer(k,[1]*(delay+2))[0]
 expected_left=[];expected_right=[]
 for t in range(1,delay+1):
  q0=[None]*(delay-t)+[0]+[1]*(t-1);q1=[None]*(delay-t)+[1]*t
  expected_left.append((2*((1+sum(v+1 for v in q0 if v is not None))%41)+t)%83)
  expected_right.append((2*((1+sum(v+1 for v in q1 if v is not None))%41)+t)%83)
 assert left[1:delay+1]==expected_left and right[1:delay+1]==expected_right
 assert left[delay+1]==(r2+delay+1)%83 and right[delay+1]==(r+delay+1)%83
 results.append(dict(delay=delay,lag_d_emission=[left[delay],right[delay]],lag_d_plus_1=[left[delay+1],right[delay+1]],result='PASS'))
assert all(((i+1)%83 not in range(0,82,2)) for i in range(0,82,2))
pathlib.Path(__file__).with_name('MECHANICS_CHECKPOINT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'forks':results,'rail_pull_property':'PASS','scope':'isolated witnesses; no natural-source zero-floor claim'},indent=2)+'\n')
