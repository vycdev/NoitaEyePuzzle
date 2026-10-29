"""Fixed screen and binding pilot decisions, exact rational E8 signs."""
from common import *
from fractions import Fraction
import stats as S

def score(q):
 s=S.score(q);s['E8_fraction']=[sum(s['lag_counts'][:8]),s['S2']]
 return s

def sign(d):
 good=sum(x>0 for x in d);bad=sum(x<0 for x in d);m=good+bad
 return dict(n=len(d),positive=good,negative=bad,ties=len(d)-m,nonzero=m,numerator=sum(math.comb(m,j) for j in range(good,m+1)),denominator=2**m,p=sum(math.comb(m,j) for j in range(good,m+1))/2**m,raw_floor=2.**(-m),Holm2_floor=min(1,2.**(1-m)),mean_decrease=float(sum(d)/len(d)) if d else None,median_decrease=float(statistics.median(d)) if d else None)

def differences(a,b):
 by={s['trial']:s for s in b};out=[]
 for s in a:
  n=by[s['trial']];assert s['S2']>0 and n['S2']>0
  out.append(Fraction(sum(n['lag_counts'][:8]),n['S2'])-Fraction(sum(s['lag_counts'][:8]),s['S2']))
 return out

def cell(a):return S.strata(a)

def screen_flags(c,ref):
 return dict(zero_doubles=c['card']['doubles']==0,**{k:v['pass'] is True for k,v in c['card']['structure'].items()},b=c['card']['scalars']['b']['pass'],C6=c['C6']['inside'],S2=c['S2']['inside'],E8=c['E8']['n']==c['n'] and c['E8']['median']<ref['E8']['median'])

def screen(ss):
 cells={a:cell([s for s in ss if s['id']==a]) for a in ['TB3',*ARMS]};flags={a:screen_flags(cells[a],cells['TB3']) for a in ARMS}
 tests={a:sign(differences([s for s in ss if s['id']==a],[s for s in ss if s['id']=='TB3'])) for a in ARMS}
 passed=[a for a in ARMS if all(flags[a].values())]
 advanced=sorted(passed,key=lambda a:(-tests[a]['median_decrease'],ARMS.index(a)))[:2]
 return dict(stage='screen',cells=cells,flags=flags,paired_descriptive=tests,passed=passed,advanced=advanced,verdict='ADVANCE' if advanced else 'NONE')

def pilot(ss,arms):
 cells={a:cell([s for s in ss if s['id']==a]) for a in ['TB3',*arms]};tests={a:sign(differences([s for s in ss if s['id']==a],[s for s in ss if s['id']=='TB3'])) for a in arms}
 adj=S.holm([tests[a]['p'] for a in arms]);flags={}
 for a,p in zip(arms,adj):
  tests[a]['Holm_p']=p;f=screen_flags(cells[a],cells['TB3']);f.pop('E8');f['binding_E8']=p<.01
  flags[a]=f
 return dict(stage='pilot',cells=cells,tests=tests,flags=flags,verdict={a:'CANDIDATE' if all(flags[a].values()) else 'NONE' for a in arms})

def finalizer(scores,kind,arms=None):
 if not scores:return dict(status='INCOMPLETE',reason='No complete score records')
 try:
  assert len({(s['id'],s['trial']) for s in scores})==len(scores),'duplicate identity'
  n=16 if kind=='screen' else 32;ids=['TB3',*(ARMS if kind=='screen' else arms)]
  assert set(s['id'] for s in scores)==set(ids),'missing/extra arm'
  for a in ids:
   z=[s for s in scores if s['id']==a];assert len(z)==n and sum(s['language']=='en' for s in z)==n//2,'cohort incomplete'
   for s in z:assert s['S2']==sum(s['lag_counts'][:32]) and len(s['opportunities'])==64,'corrupt count'
  return dict(status='PASS',result=screen(scores) if kind=='screen' else pilot(scores,arms))
 except (AssertionError,KeyError,ValueError) as e:return dict(status='DISCREPANCY',reason=str(e))
