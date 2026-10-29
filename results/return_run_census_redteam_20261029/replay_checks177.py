import json,csv,hashlib,math,itertools,re,sys
from pathlib import Path
import step177_replay as m
P=Path(__file__).parent; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/return_run_discriminator_20261029')
def pair_from_mask(v):
 a=[7,0]+[0]*len(v);b=[7,1]+[0 if x else 1 for x in v];return [a,b]
def fixtures():
 result={};
 def check(name,condition):
  assert condition,name;result[name]='PASS'
 for n in [3,4,7,8,13,64,65]:
  a=m.calc(pair_from_mask([True]*n)); e=min(n,64)
  check('maximal_length_'+str(n),a==[e,int(e>=4),int(e>=8),1. if e>=2 else 0.,min(e,32),e])
 for lag in [1,32,64]:
  v=[False]*64;v[lag-1]=True;a=m.calc(pair_from_mask(v)); check('lag_'+str(lag),a==[1,0,0,0.,int(lag<=32),1])
 v=[False]*64+[True];check('lag65_clipped',m.calc(pair_from_mask(v))==[0,0,0,None,0,0])
 check('no_prefix',m.calc([[0,1,2],[9,1,2]])==[0,0,0,None,0,0])
 check('identical',m.calc([[1,2,3],[1,2,3]])==[0,0,0,None,0,0])
 check('no_later_opportunity',m.calc([[1,2],[1,3]])==[0,0,0,None,0,0])
 check('zero_returns',m.calc(pair_from_mask([False]*64))==[0,0,0,None,0,0])
 check('missing_break',m.seg([True,True,False,True,True])==[(0,2),(3,5)])
 check('impure_boundary',m.seg([True,True,False,True,True,True,True,False])==[(0,2),(3,7)])
 a=pair_from_mask([True]*3); b=pair_from_mask([True]*4); b[0][0]=8;b[1][0]=8; check('distinct_pairs_never_join',m.calc(a+b)==[4,1,0,1.,7,7])
 check('two_runs_maximal',m.seg([True]*4+[False]+[True]*8)==[(0,4),(5,13)])
 check('clustered_vs_isolated',m.calc(pair_from_mask([True]*4+[False]*4))[0]==4 and m.calc(pair_from_mask([True,False]*4))[0]==1)
 # A three-message packet where only (0,1) returns; deletion removes those returns.
 a=[7,0,0,0,0,0];b=[7,1,0,0,0,0];c=[8,2,3,4,5,6];check('fixed_pair_deletion',m.calc([a,b,c])==[4,1,0,1.,4,4] and m.calc([a,b,c],True)==[0,0,0,None,0,0])
 return result
def parity(p):
 return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def parity_check():
 data=m.packets(2)['TB3']; assert parity([1,0]+list(range(2,83)))==1
 for z in data:
  k=z['key']; assert all(len(x)==16 for x in k['pairs']); signs=[parity(a) for a in k['actions']]; assert len(set(signs))==1
 return {'transposition_parity':'odd','saved_tb3_action_relative_parity':'even','packets':len(data)}
def compare():
 pin=json.load(open(SRC/'CENSUS.json'))['statistics_pin']; raw=Path(pin['path']).read_bytes(); assert len(raw)==pin['bytes'] and hashlib.sha256(raw).hexdigest()==pin['sha256']
 historical={}
 for l in raw.splitlines():
  x=json.loads(l); k=(x['cohort'],x['trial']);assert k not in historical; historical[k]=x
 mine={}; n=0;errors=[]
 for l in open(P/'generated'/'replay_packet_statistics.jsonl'):
  x=json.loads(l); k=(x['cohort'],x['trial']); key=k+(x['reading'],);assert key not in mine;mine[key]=x['values']; n+=1
 assert len(historical)==2432 and len(mine)==4864
 for (cohort,trial),z in historical.items():
  for reading in ['full','without_E1W1']:
   old=z[reading];new=mine[(cohort,trial,reading)]
   for i,name in enumerate(['Lmax','N4','N8','RF','S2','returns']):
    a,b=new[i],old[name]
    if a is None or b is None:ok=a is b
    else:ok=abs(a-b)<=1e-12
    if not ok:errors.append([cohort,trial,reading,name,a,b])
 def table(name):
  a=list(csv.DictReader(open(P/('replay_'+name))));b=list(csv.DictReader(open(SRC/name))); keys=['cohort','mode','reading']+(['statistic'] if name.startswith('rank') else []);aa={tuple(z[k] for k in keys):z for z in a};bb={tuple(z[k] for k in keys):z for z in b}; bad=[]
  for k in aa.keys()|bb.keys():
   if k not in aa or k not in bb:bad.append([k,'missing']);continue
   for col in aa[k]:
    a,b=aa[k][col],bb[k][col]
    try:ok=abs(float(a)-float(b))<=1e-12
    except ValueError:ok=a==b
    if not ok:bad.append([k,col,a,b])
  return {'rows':len(aa),'mismatches':bad}
 return {'historical_statistics_sha256':pin['sha256'],'packets':len(historical),'readings':n,'fields_compared':n*6,'packet_mismatches':errors,'rank_tables':table('rank_tables.csv'),'run_rates':table('run13_rates.csv')}
if __name__=='__main__':
 if sys.argv[1]=='fixture':print(json.dumps({'fixtures':fixtures(),'parity':parity_check()},indent=2))
 elif sys.argv[1]=='compare':print(json.dumps(compare(),indent=2))
