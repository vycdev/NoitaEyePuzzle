"""Serialized allocation and deliberate consumer faults for 713."""
import copy, json, pathlib
from study713 import aggregate, bootstrap, markdown, ROLES
from rebuild713 import rebuild, render
P=pathlib.Path(__file__).resolve().parent

def fixture(t,role,lang,book,oddh,oddo,evenh,eveno,corner=True):
 h=[0]*64;o=[0]*64;h[0]=oddh;o[0]=oddo;h[1]=evenh;o[1]=eveno
 a=[h,o,[0]*64,[0]*64];pairs=[]
 for i in range(9):
  for j in range(i+1,9):pairs.append([i,j,1,oddh,oddo,evenh,eveno] if not pairs else [i,j,1,0,0,0,0])
 return dict(trial=t,id=role,language=lang,book=book,corner=corner,arrays=a,pairs=pairs)

def serialized(xs):return json.loads(json.dumps(xs))
def consume(xs):
 c=aggregate(xs);b=bootstrap(xs,20);return c,b,markdown(c,b)
def shift(xs):
 ys=copy.deepcopy(xs)
 for r in ys:
  r['arrays']=[x[-1:]+x[:-1] for x in r['arrays']]
 return consume(ys)
def reverse(xs):
 ys=copy.deepcopy(xs)
 for r in ys:
  for x in r['arrays']:
   for i in range(0,64,2):x[i],x[i+1]=x[i+1],x[i]
 return consume(ys)
def omitden(xs):
 ys=copy.deepcopy(xs)
 for r in ys:r['arrays'][1]=[1 if x else 0 for x in r['arrays'][1]]
 return consume(ys)
def swaprole(xs):
 ys=copy.deepcopy(xs)
 for r in ys:r['id']={'K0':'R_6_3','R_6_3':'K0'}.get(r['id'],r['id'])
 return consume(ys)
def swaptrial(xs):
 ys=copy.deepcopy(xs); ts=sorted({r['trial'] for r in ys})
 for r in ys:
  if r['id']=='R_6_3':r['trial']=ts[1] if r['trial']==ts[0] else ts[0] if r['trial']==ts[1] else r['trial']
 return consume(ys)
def pooled_before_condition(xs):
 ys=copy.deepcopy(xs)
 for r in ys:r['corner']=True
 return consume(ys)
def undefined_zero(xs):
 c,b,m=consume(xs)
 for v in c.values():
  for x in v['bins']:
   if x['D'] is None:x['D']=0
 return c,b,markdown(c,b)
def bad_event_resample(xs):
 # Deliberate wrong consumer: sample individual binary opportunities by arm,
 # discarding block identities and cross-arm dependence.
 import numpy as np
 rng=np.random.default_rng(773);out=[]
 for _ in range(20):
  ds=[]
  for role in ('K0','R_6_3'):
   v=[r for r in xs if r['id']==role];rates=[]
   for parity in (0,1):
    h=sum(sum(r['arrays'][0][parity::2]) for r in v);n=sum(sum(r['arrays'][1][parity::2]) for r in v)
    events=[1]*h+[0]*(n-h);rates.append(float(np.mean(rng.choice(events,n,replace=True))))
   ds.append(rates[1]-rates[0])
  out.append(ds[1]-ds[0])
 return out

def run():
 base=[]
 for t in range(16):
  for role in ROLES:
   # Paired role contrast varies by block; corner differs by block.
   base.append(fixture(t,role,'en' if t%2==0 else 'fi',t%4,1,10,2+(t%3 if role=='R_6_3' else 0),10,t%3==0))
 a=serialized(base);correct=consume(a);assert consume(list(reversed(a)))==correct
 assert rebuild(a)==correct[0] and render(correct[0],correct[1]['primary'],correct[1]['interval'],correct[1]['undefined'])==correct[2]
 faults={'lag_shift':shift,'parity_reversal':reverse,'denominator_omission':omitden,'role_swap':swaprole,'trial_swap':swaptrial,'pool_before_condition':pooled_before_condition,'undefined_to_zero':undefined_zero}
 observed={}
 for name,fn in faults.items():
  result=fn(a);observed[name]=result!=correct;assert observed[name],name
 observed['event_instead_of_block_resampling']=bad_event_resample(a)!=correct[1]['draws'];assert observed['event_instead_of_block_resampling']
 # 4096 distinct synthetic blocks go through the same JSON/report path.
 planted=[]
 for t in range(4096):
  for role in ROLES:planted.append(fixture(t,role,'en' if t%2==0 else 'fi',t%9,1,10,3 if role=='R_6_3' else 1,10))
 c,b,m=consume(serialized(planted));assert abs(b['primary']-.2)<1e-12 and abs(c['all/K0/all']['bins'][-1]['D'])<1e-12
 # Simpson reversal: group mean positive, pooled effect negative due to weights.
 x=[fixture(0,'K0','en',1,0,1,0,1),fixture(0,'R_6_3','en',1,1,10,2,10),fixture(0,'R_6_3_NULL','en',1,0,1,0,1),fixture(1,'K0','fi',2,0,1,0,1),fixture(1,'R_6_3','fi',2,80,100,1,1),fixture(1,'R_6_3_NULL','fi',2,0,1,0,1)]
 cc,bb,_=consume(serialized(x));d=cc['all/R_6_3/all']['bins'][-1]['D'];assert d<0 and bb['primary']>0

 # Own-corner selection confounded with language and book must remain conditioned.
 conf=[]
 for t in range(4):
  for role in ROLES:
   en=t<2; corner=(en if role=='K0' else not en)
   conf.append(fixture(t,role,'en' if en else 'fi',1 if en else 2,1,10,3 if en else 1,10,corner))
 confc,_,_=consume(serialized(conf));assert confc['all/K0/own_corner']['bins'][-1]['D']>.19 and confc['all/R_6_3/own_corner']['bins'][-1]['D']==0
 receipt={'status':'PASS','reverse_storage':True,'faults_detected':observed,'full_size_planted_primary':b['primary'],'simpson_pooled_D':d,'simpson_group_mean':bb['primary'],'missing':[],'language_book_confounded_selection':True,'independent_json_markdown':True}
 (P/'REPORT_CONTROLS_PARTIAL.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(receipt)
if __name__=='__main__':run()
