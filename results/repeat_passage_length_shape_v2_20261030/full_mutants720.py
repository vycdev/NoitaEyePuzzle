import json,pathlib,types
D=pathlib.Path(__file__).resolve().parent;source=(D/'consumer720.py').read_text();clean=types.ModuleType('clean');exec(compile(source,'clean','exec'),clean.__dict__)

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

rows=[]
for i in range(16384):
 for a in (clean.ARMS if i<4096 else clean.ARMS[:2]):
  h={27:1,28:8,30:9} if i<4096 else ({25:5,28:8,30:5} if i%2 else {24:3,28:1})
  rows.append(dict(trial=str(i),arm=a,language='en' if i%2==0 else 'fi',book=str(i%9),corner=i%4!=0,hist=h))
base=clean.summary(rows)
mutations={'threshold27':('k<=28','k<=27'),'character_weight':('Fraction(q,p) if p else None','Fraction(sum(k*v for k,v in h.items() if k<=28),sum(k*v for k,v in h.items())) if p else None'),'fixed_bin':('b=max(h.values(),default=0)','b=h.get(28,0)'),'wrong_arm':("r['arm']==arm and","r['arm']!=arm and"),'wrong_language':("r['language']==scope)","r['language']!=scope)"),'wrong_corner':("not corner or r['corner']","not corner or not r['corner']"),'denominator_omission':('Fraction(q,p) if p else None','Fraction(q) if p else None')}
result={}
for name,(old,new) in mutations.items():
 assert source.count(old)==1
 m=types.ModuleType(name);exec(compile(source.replace(old,new),name,'exec'),m.__dict__);result[name]=m.summary(rows)!=base;assert result[name],name
# Empty groups are injected in a full-allocation fixture to make undefined conversion observable.
empty=[dict(r,hist={}) if r['trial']=='1' else r for r in rows];m=types.ModuleType('undefined');exec(compile(source.replace('Fraction(q,p) if p else None','Fraction(q,p) if p else Fraction(0)'),'undefined','exec'),m.__dict__);result['undefined_to_zero']=m.summary(empty)!=clean.summary(empty);assert result['undefined_to_zero']
# Same unchanged half-open records supply both full-allocation histogram routes.
w={'i':0,'j':1,'start':4,'end':32,'other_start':7,'other_end':35,'length':28};m=types.ModuleType('inclusive');exec(compile(source.replace("range(w['start'],w['end'])","range(w['start'],w['end']+1)"),'inclusive','exec'),m.__dict__)
a=[dict(r,hist=dict(clean.histogram([w]))) for r in rows];b=[dict(r,hist=dict(m.histogram([w]))) for r in rows];result['inclusive_end']=m.summary(b)!=clean.summary(a);assert result['inclusive_end']
m=types.ModuleType('pooled');exec(compile(source.replace("(r['language'],str(r['book']),tuple(sorted(arms)))","('all','all',())"),'pooled','exec'),m.__dict__);result['pooled_strata']=m.bootstrap(rows,20)!=clean.bootstrap(rows,20);assert result['pooled_strata']
m=types.ModuleType('unpaired');exec(compile(source.replace('idx=rng.integers(0,len(ids),size=len(ids));totals[rep]+=mat[idx].sum(axis=0)','for j in range(len(names)): totals[rep,j]+=mat[rng.integers(0,len(ids),size=len(ids)),j,:].sum(axis=0)'),'unpaired','exec'),m.__dict__);result['independent_role_draws']=draw_calls(m,rows)==30*draw_calls(clean,rows);assert result['independent_role_draws']
(D/'FULL_MUTANTS.json').write_text(json.dumps({'status':'PASS','mutants':result,'allocation':45056,'bootstrap_draws_for_mutant':20},indent=2,sort_keys=True)+'\n')
