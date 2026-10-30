"""Build the owned consumer from exact permitted685 utility definitions."""
from common701 import *
s=(ROOT/'results/marathon34_20261030/analysis685.py').read_text()
header='''"""Step701 consumers: inherited661 E/floors plus frozen mask verdict."""
from common701 import *
sys.path.insert(0,str(D/'reused611'))
import study599 as T
from second701 import verify
from scipy.stats import binom
L=(98,102,117,101,136,123,118,119,113);OFF=[sum(L[:i]) for i in range(9)]
TARGET=dict(R=363,J=111,M=252)
'''
body=s[s.index('def graph('):s.index('def ratio(')]
body=body.replace("r['point']=all", "r.update(mask_routes(p['S']));r['A']=p.get('A',{}).get('primary',0);r['A_any']=p.get('A',{}).get('any',0)\n    r['point']=all")
body=body.replace("'M','S2','E8','flatness'", "'M','S2','E8','flatness'")
body=body.replace("'M_alone','run13')", "'M_alone','run13','exact_mask','shape_mask')")
body=body.replace("z['binding_floors']=", "z['A_sum']=sum(r.get('A',0) for r in v);z['A_any_sum']=sum(r.get('A_any',0) for r in v);z['mask_events_per_expected_window']=sum(r['exact_mask'] for r in v)/z['A_sum'] if z['A_sum'] else None;z['run_events']=[dict(trial=r['trial'],runs=r['run_events']) for r in v if r['run_events']];z['mask_trials']=[r['trial'] for r in v if r['exact_mask']];z['median_J_exact95']=median_ci([r['J'] for r in v])\n            z['binding_floors']=")
(D/'analysis701.py').write_text(header+'''MASK='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
SHAPE='0'*4+'1'*4+'0'*4+'1'*13
def mask_routes(S):
 events=[];opening=[];shape=[]
 for i,j in itertools.combinations(range(len(S)),2):
  n=min(len(S[i]),len(S[j]));bits=''.join('1' if S[i][t]==S[j][t] else '0' for t in range(n));d=next((t for t,x in enumerate(bits) if x=='0'),n)
  if d>=13:opening.append(dict(pair=[i,j],position=0,length=d,kind='opening'))
  # Binding 13-run statistic retains the inherited post-first-fork lag1..64 horizon.
  lo=d+1;hi=min(n,d+65);t=lo
  while t<hi:
   if bits[t]=='0':t+=1;continue
   end=t+1
   while end<hi and bits[end]=='1':end+=1
   if end-t>=13:events.append(dict(pair=[i,j],position=t,length=end-t,kind='post-fork',lag=t-d))
   t=end
  for t in range(d,max(d,n-len(SHAPE)+1)):
   if bits[t:t+len(SHAPE)]==SHAPE:shape.append(dict(pair=[i,j],position=t))
 return dict(exact_mask=''.join('1' if a==b else '0' for a,b in zip(S[0],S[1]))[:49]==MASK,shape_mask=bool(shape),shape_events=shape,run13=bool(events),run_events=events,opening_run_events=opening)
def median_ci(xs,alpha=.05):
 if not xs:return [None,None]
 a=sorted(xs);n=len(a);k=0
 while k+1<=n//2 and float(binom.cdf(k,n,.5))<=alpha/2:k+=1
 return [a[max(0,k-1)],a[min(n-1,n-k)]]
''' +body)
# Reuse display code only. All verdict logic is independently specified below.
with (D/'analysis701.py').open('a') as f:
 f.write(s[s.index('def table('):s.index('def write_tables(')])
