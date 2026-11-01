print('799_PILOT_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from spec799 import *
from observer799 import canonical,patterns
from cnf799 import project
from historical799 import project as historical
clock('stage3_before_pilot')
assert read('CONTROLS.json')['passed'] and read('RUNTIME_CONTROLS.json')['passed']
# Predeclared smallest complete slices: R6/A2/k1/d1 and R6/A2/k2/d1.
rows=[]
for p in [x for x in cells() if name(x) in ['R6A2K1D1','R6A2K2D1']]:
 t=time.monotonic();path=D/'generated'/('pilot_'+name(p)+'.tsv')
 out,err=run([str(D/'generated/catalogue799'),str(p['n']),str(p['a']),str(p['k']),str(p['d']),p['law'],'0',str(path),'0']);physical=time.monotonic()-t
 cat={}
 for line in path.read_text().splitlines():
  pair,c,w=line.split('\t');ct,pt=pair.split('/');c=tuple(map(int,ct));v=tuple(map(int,pt));cat.setdefault(c,set()).add((v[:5],v[5:]))
 t=time.monotonic();newclasses=0
 for c in patterns(7,p['n']):
  got=project(p,(c[:5],c[5:]));assert got==cat.get(c,set()),('NEW_PILOT',p,c);newclasses+=len(got)
 newtime=time.monotonic()-t;histtime=None;raw=None
 if p['k']==2:
  t=time.monotonic();raw=0
  for c in patterns(7,p['n']):
   got,r=historical(p,(c[:5],c[5:]));assert got==cat.get(c,set()),('HIST_PILOT',p,c);raw+=r
  histtime=time.monotonic()-t
 rows.append(dict(cell=name(p),physical=physical,new=newtime,historical=histtime,fibres=len(list(patterns(7,p['n']))),classes=newclasses,raw_historical=raw))
 save('PILOT_PROGRESS.json',rows)
# Forecast physical pair cost from observed pilot plus a 2us/pair conservative floor;
# SAT cost scales by cell arity/bank selector options, with an explicit factor2.
cs=read('DOMAIN_COUNTS.json');pairs=sum(x['pairs'] for x in cs)
physical_est=max(sum(r['physical'] for r in rows)/sum(x['pairs'] for x in cs if x['cell'] in [r['cell'] for r in rows]),2e-6)*pairs
newbase=max(r['new'] for r in rows);histbase=next(r['historical'] for r in rows if r['historical'] is not None)
# Two CNF arities differ mildly for short tableaux; bank-selector overhead is measured
# additionally before release on one N7/A3/I k2 ciphertext, not a search benchmark.
p=next(x for x in cells() if name(x)=='I7A3K2D3');c=(0,1,2,3,4,0,2);t=time.monotonic();project(p,(c[:5],c[5:]));costnew=time.monotonic()-t
t=time.monotonic();historical(p,(c[:5],c[5:]));costhist=time.monotonic()-t
new_est=max(newbase/877,costnew)*sum(len(list(patterns(7,x['n']))) for x in cells())
hist_est=max(histbase/877,costhist)*sum(len(list(patterns(7,x['n']))) for x in cells() if x['k']==2)
forecast=2*(physical_est*3+new_est*3+hist_est*3)+1800
remaining=10800-(time.time()-START)
passgate=forecast<remaining
save('PILOT_GATE.json',dict(passed=passgate,label='PASS' if passgate else 'PILOT_TOO_SLOW',rows=rows,exact_sensitivity=True,physical_estimate=physical_est,new_estimate=new_est,historical_estimate=hist_est,factor=2,rebuilds=2,delivery_reserve=1800,forecast_seconds=forecast,remaining_seconds=remaining,scope='k1 historical and original nine-body source remain INPUT_LIMITED'))
clock('stage3_pilot_checkpoint');assert passgate,'PILOT_TOO_SLOW'
