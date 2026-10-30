"""Pre-pilot execution of code mutants. Fixture truths are constants below, fixed before execution."""
import copy,json,pathlib,types
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent
source=(D/'consumer720.py').read_text(); mod=types.ModuleType('clean');exec(compile(source,'consumer720.py','exec'),mod.__dict__)

def draw_calls(module, rows):
 import numpy as np
 original=np.random.default_rng
 calls=[]
 class Spy:
  def __init__(self,seed):self.inner=original(seed)
  def integers(self,*a,**kw):calls.append(1);return self.inner.integers(*a,**kw)
 np.random.default_rng=lambda seed:Spy(seed)
 try:module.bootstrap(rows,1)
 finally:np.random.default_rng=original
 return len(calls)

# Hand calculations: [25x5,28x8,30x5] -> Q=13/18, B=8/18;
# [24x3,28x1] -> Q=1, B=3/4; empty -> undefined. Half-open [4,32) -> 28.
# K0 en corners: first two; fi corners: third (empty); noncorner: length 30.
rows=[]
def block(t,lang,book,h,corner,arms=mod.ARMS):
 for a in arms: rows.append(dict(trial=t,arm=a,language=lang,book=book,hist=h,corner=corner))
block('10','en',10,{25:5,28:8,30:5},True)
block('2','en',10,{24:3,28:1},True)
block('3','fi',2,{},True)
block('4','fi',2,{30:5},False,mod.ARMS[:2])
truth={'n':2,'undefined':0,'below':0,'equal':1,'above':1,'mid':.25,'band':[13/18,1.0],'inside':True,'resolution':.5}
assert mod.summary(rows)['en/K0']['rank']['Q']==truth
assert mod.summary(rows)['fi/K0']['rank']['Q']['undefined']==1
assert mod.summary(rows)['all/K0']['rank']['B']['mid']==.25
w=[{'i':0,'j':1,'start':4,'end':32,'other_start':7,'other_end':35,'length':28}]
assert mod.histogram(w)=={28:1}
for bad in [rows+[rows[0]],rows[1:]]:
 try:mod.checked(bad)
 except AssertionError:pass
 else:raise AssertionError('missing/duplicate not rejected')
# A scope with no selected corners must have no numeric rank or band.
empty_corners=[dict(r,corner=False) for r in rows]
e=mod.summary(empty_corners)['all/K0']['rank']['Q']
assert (e['n'],e['mid'],e['band'],e['resolution'])==(0,None,None,None)
assert mod.bootstrap(empty_corners,20)['all/K0/Q']=={'defined':0,'undefined':20,'interval':None}
# Different language and arm values, corner membership, and arm-allocation confounding.
for r in rows:
 if r['arm']=='R_6_3':r['hist']={30:3}
# Syntactic replacement changes and executes the real consumer functions.
mutations={
 'threshold27':('k<=28','k<=27'),
 'inclusive_end':("range(w['start'],w['end'])","range(w['start'],w['end']+1)"),
 'character_weight':('Fraction(q,p) if p else None','Fraction(sum(k*v for k,v in h.items() if k<=28),sum(k*v for k,v in h.items())) if p else None'),
 'fixed_bin':('b=max(h.values(),default=0)','b=h.get(28,0)'),
 'wrong_arm':("r['arm']==arm and", "r['arm']!=arm and"),
 'wrong_language':("r['language']==scope)","r['language']!=scope)"),
 'wrong_corner':("not corner or r['corner']","not corner or not r['corner']"),
 'denominator_omission':('Fraction(q,p) if p else None','Fraction(q) if p else None'),
 'undefined_to_zero':("Fraction(q,p) if p else None","Fraction(q,p) if p else Fraction(0)"),
 'independent_role_draws':('idx=rng.integers(0,len(ids),size=len(ids));totals[rep]+=mat[idx].sum(axis=0)','for j in range(len(names)): totals[rep,j]+=mat[rng.integers(0,len(ids),size=len(ids)),j,:].sum(axis=0)'),
 'pooled_strata':("(r['language'],str(r['book']),tuple(sorted(arms)))","('all','all',())")}
rejected={}
for name,(old,new) in mutations.items():
 assert source.count(old)==1,(name,source.count(old))
 mutant=types.ModuleType(name);exec(compile(source.replace(old,new),name,'exec'),mutant.__dict__)
 try:
  if name=='inclusive_end':
   clean=copy.deepcopy(rows); changed=copy.deepcopy(rows); clean[0]['hist']=dict(mod.histogram(w));changed[0]['hist']=dict(mutant.histogram(w))
   rejected[name]=mutant.summary(changed)!=mod.summary(clean) and mutant.histogram(w)!=mod.histogram(w)
  elif name=='pooled_strata':rejected[name]=mutant.strata_for(rows)[1]!=mod.strata_for(rows)[1] and mutant.bootstrap(rows,20)!=mod.bootstrap(rows,20)
  elif name=='independent_role_draws':rejected[name]=draw_calls(mutant,rows)==30*draw_calls(mod,rows)
  else:rejected[name]=mutant.summary(rows)!=mod.summary(rows)
 except (AssertionError,ZeroDivisionError,KeyError):rejected[name]=True
 assert rejected[name],name
# Full requested unequal allocation fixture, fixed truth from allocation arithmetic.
full=[]
for i in range(16384):
 arms=mod.ARMS if i<4096 else mod.ARMS[:2]
 for a in arms:full.append(dict(trial=str(i),arm=a,language='en' if i%2==0 else 'fi',book=str(i%9),corner=i%4==0,hist={28:8,25:5,30:5}))
by=mod.checked(full);assert len(by)==16384 and len(full)==45056
for a,expected in zip(mod.ARMS,(16384,16384,4096,4096,4096)):
 assert sum(r['arm']==a for r in full)==expected
# Record what was actually established; independent complete consumer reconstruction is separate.
(D/'MUTANT_CONTROLS.json').write_text(json.dumps({'status':'PARTIAL','mutants_executed_and_rejected':rejected,'literal_truth':truth,'full_fixture_allocation':{a:sum(r['arm']==a for r in full) for a in mod.ARMS},'remaining':'independent complete JSON/Markdown/bootstrap reconstruction and full-allocation consumer run'},sort_keys=True,indent=2)+'\n')
