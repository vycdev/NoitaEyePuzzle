"""Production selection/finalizer, with exact rational signs and branch fixtures."""
from common import *
from fractions import Fraction
sys.path.append(str(PRIOR))
import stats as S
def scores(qs):return [S.score(q)|{'E8_fraction':[sum(S.recount(q['S'])['lag_counts'][:8]),S.recount(q['S'])['S2']]} for q in qs]
def sign(d):
 good=sum(x>0 for x in d);bad=sum(x<0 for x in d);m=good+bad;num=sum(math.comb(m,j) for j in range(good,m+1))
 return dict(n=len(d),positive=good,negative=bad,ties=len(d)-m,nonzero=m,numerator=num,denominator=2**m,p=num/2**m,raw_floor=2.**(-m),median_decrease=float(statistics.median(d)))
def differences(a,b):
 by={s['trial']:s for s in b};return [Fraction(sum(by[s['trial']]['lag_counts'][:8]),by[s['trial']]['S2'])-Fraction(sum(s['lag_counts'][:8]),s['S2']) for s in a]
def floorhits(c):return [c['card']['structure'][k]['hits'][0] for k in THRESHOLDS]
def flags(c,ref):return dict(no_doubles=c['card']['doubles']==0,**{k:c['card']['structure'][k]['hits'][0]>=2 for k in THRESHOLDS},b=c['card']['scalars']['b']['pass'],C6=c['C6']['inside'],S2=c['S2']['inside'],E8=c['E8']['n']==c['n'] and c['E8']['median']<ref['E8']['median'])
def select(cells,tests):
 eligible=[a for a in ARMS if cells[a]['card']['doubles']==0 and min(floorhits(cells[a]))>=2]
 rank=lambda a:(-tests[a]['median_decrease'],ARMS.index(a));selected=sorted(eligible,key=rank)[:2]
 best=max(ARMS,key=lambda a:(sum(floorhits(cells[a])),-ARMS.index(a))) if not eligible else None
 return dict(eligible=eligible,selected=selected,most_floor_hits=best,verdict='SELECTED' if selected else 'FRONTIER: NO JOINT CELL')
def finalize(ss,kind,arms):
 try:
  n={'development':8,'screen':16,'pilot':32}[kind];ids=['TB3',*arms];assert set(s['id'] for s in ss)==set(ids),'missing/extra arm';assert len({(s['id'],s['trial']) for s in ss})==len(ss),'duplicate'
  trialsets=[]
  for a in ids:
   g=[s for s in ss if s['id']==a];assert len(g)==n and sum(s['language']=='en' for s in g)==n//2,'incomplete/unbalanced';trialsets.append(set(s['trial'] for s in g))
   for s in g:assert s['S2']>0 and s['S2']==sum(s['lag_counts'][:32]) and len(s['opportunities'])==64,'bad counts'
  assert all(t==trialsets[0] for t in trialsets),'unpaired'
  cells={a:S.strata([s for s in ss if s['id']==a]) for a in ids};tests={a:sign(differences([s for s in ss if s['id']==a],[s for s in ss if s['id']=='TB3'])) for a in arms}
  if kind=='development':z=select(cells,tests)
  elif kind=='screen':
   fs={a:flags(cells[a],cells['TB3']) for a in arms};advanced=[a for a in arms if all(fs[a].values())];z=dict(flags=fs,advanced=advanced,verdict={a:'PASS' if a in advanced else 'NONE' for a in arms})
  else:
   adj=S.holm([tests[a]['p'] for a in arms]);fs={}
   for a,p in zip(arms,adj):
    tests[a]['Holm_p']=p;f=flags(cells[a],cells['TB3']);f.pop('E8');f['binding_E8']=p<.01;fs[a]=f
   z=dict(flags=fs,verdict={a:'CANDIDATE' if all(fs[a].values()) else 'NONE' for a in arms})
  return dict(status='PASS',kind=kind,cells=cells,paired_descriptive=tests,**z)
 except (AssertionError,KeyError,ValueError,ZeroDivisionError) as e:return dict(status='DISCREPANCY',reason=str(e))
def controller(power,advanced,pilot=None):
 if not advanced:return 'NONE'
 if not power:return 'POWER STOP'
 if pilot is None:return 'PILOT READY'
 return 'CANDIDATE' if 'CANDIDATE' in pilot.values() else 'NONE'
def rehearse(name,actual=None,kind='development',arms=ARMS):
 import copy
 def c(hits):return {'card':{'doubles':0,'structure':{k:{'hits':[hits,hits]} for k in THRESHOLDS}}}
 cells={a:c(0) for a in ARMS};tests={a:{'median_decrease':i/100} for i,a in enumerate(ARMS)}
 assert select(cells,tests)['verdict']=='FRONTIER: NO JOINT CELL';cells[ARMS[0]]=c(2);assert select(cells,tests)['selected']==ARMS[:1]
 cells={a:c(2) for a in ARMS};assert select(cells,tests)['selected']==ARMS[-1:-3:-1]
 cells[ARMS[-1]]['card']['doubles']=1;assert ARMS[-1] not in select(cells,tests)['selected']
 assert controller(False,['a'])=='POWER STOP' and controller(True,[])=='NONE' and controller(True,['a'])=='PILOT READY' and controller(True,['a'],{'a':'NONE'})=='NONE' and controller(True,['a'],{'a':'CANDIDATE'})=='CANDIDATE'
 assert sign([Fraction(1,3),-Fraction(1,3),Fraction(0)])['p']==.75;assert S.holm([.001,.009])==[.002,.009]
 assert finalize([],kind,arms)['status']=='DISCREPANCY'
 tested=['no_joint','one_selected','top_two','doubles_reject','POWER STOP','NONE','PILOT READY','CANDIDATE','ties','Holm','empty']
 if actual:
  assert finalize(actual,kind,arms)['status']=='PASS'
  assert finalize(actual+actual[:1],kind,arms)['status']=='DISCREPANCY'
  assert finalize(actual[:-1],kind,arms)['status']=='DISCREPANCY';tested+=['real_finalizer','duplicate','incomplete']
 save(name,dict(status='PASS',branches=tested,kind=kind));return True
