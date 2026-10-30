"""Pre-main coherent instruments, graph and failure-status rehearsals."""
import copy,datetime,json,pathlib,traceback
from independent import graph,FLOORS,measure,NAMES
from exporter import ARMS,summary,paired,supplemental,status
from audit import OLD,preflight
D=pathlib.Path(__file__).resolve().parent
cases={};errors=[]
def run(name,fn):
 try:fn();cases[name]='PASS'
 except Exception as e:cases[name]='FAIL';errors.append({'name':name,'error':repr(e),'traceback':traceback.format_exc()})
def graph_tests():
 tri=json.loads((OLD/'generated/controls/triangles.json').read_text());assert [x['n'] for x in tri]==[24,25]
 for p in tri:
  r=graph(p['S'],p['H']);assert r['triangle_agreements']==p['n'] and r['triangle_failures']==0
 h=copy.deepcopy(tri[1]['H']);h[0]['arrows'][0][1],h[0]['arrows'][1][1]=h[0]['arrows'][1][1],h[0]['arrows'][0][1]
 assert graph(tri[1]['S'],h)['triangle_failures']>0 and graph(tri[1]['S'],tri[1]['H'],cap=0)['closure_status']=='UNKNOWN'
 z=measure(dict(S=[[0] for _ in range(9)],H=[],id='K0',trial=0,language='en',book='z'));assert z['S2']==0 and z['E8'] is None and z['occupancy_1_4'] is None and not z['corner']
def row(t,a,n):
 h=[0]*64;h[0]=6;h[4]=8;left=n-14
 for i in range(8,16):h[i]=min(left,36);left-=h[i]
 assert not left
 r=dict(trial=t,id=a,language='en' if t%2==0 else 'fi',book='test',lag_counts=h,opportunities=[36]*64,S2=sum(h[:32]),E8=sum(h[:8])/sum(h[:32]),doubles=0,closures=69,closure_status='AT_LEAST',max_offsets=0,triangle_failures=0,passages=18,extras=13,noncommuting=119,triangle_agreements=25,joint=True,corner=True,hits={k:True for k in FLOORS})
 for name,(lo,hi) in zip(NAMES,((0,4),(4,8),(8,16),(16,32),(32,64))):r['occupancy_'+name]=sum(h[lo:hi])/sum(r['opportunities'][lo:hi])
 return r
def instrument(name,series,expected,mid):
 rows=[row(t,a,50 if a=='K0' else series[int(a[-1])-1]) for t in range(64) for a in ARMS]
 s=summary(rows);c=paired(rows,10000);e=supplemental(rows,10000);js,md=status('OK',rows);assert js['summary']==s and all(a in md for a in ARMS)
 assert all(s[a]['all']['J']==s[a]['all']['C']==64 for a in ARMS)
 nojoint=copy.deepcopy(rows)
 for q in nojoint:q.update(passages=0,joint=False,corner=False);q['hits']['passages']=False
 assert all(summary(nojoint)[a]['all']['J']==summary(nojoint)[a]['all']['C']==0 for a in ARMS)
 for d,x in enumerate(expected,1):
  z=c['contrasts'][f'R_6_{d+1} minus R_6_{d}']['S2'];assert z['mean']==x and z['interval95']==[float(x)]*2
 for d in (1,2,4,5):
  x=series[d-1]-series[2];z=c['contrasts'][f'R_6_{d} minus R_6_3']['S2'];assert z['mean']==x and z['interval95']==[float(x)]*2
 for a in ARMS:
  assert e['floor_margin_ids'][a]['S2_44_45_95_96']==[]
  assert all(e['floor_margin_ids'][a][f]==list(range(64)) for f in FLOORS)
 for d in (2,3,4):assert e['local_reversal_ids']['S2'][str(d)]==(list(range(64)) if mid==d else [])
 assert all(v['mean']==0 and v['interval95']==[0.,0.] for v in e['late_minus_early_changes'].values())
 # A permuted delay assignment must not pass the fixed expected contrast vector.
 mutated=copy.deepcopy(rows)
 for r in mutated:
  if r['id']=='R_6_1':r['id']='R_6_2'
  elif r['id']=='R_6_2':r['id']='R_6_1'
 if name!='constant':assert paired(mutated,8)['contrasts']['R_6_2 minus R_6_1']['S2']['mean']!=expected[0]
 # Wrong-bin/denominator mutations visibly change the fixed early ratio.
 assert all(r['occupancy_1_4']==6/144 and r['occupancy_5_8']==8/144 for r in rows)
 assert sum(rows[0]['lag_counts'][0:5])/sum(rows[0]['opportunities'][0:5])!=6/144
 assert sum(rows[0]['lag_counts'][:4])/sum(rows[0]['opportunities'][:3])!=6/144
 for invalid in (rows[:-1],rows+[rows[0]]):
  try:summary(invalid);raise AssertionError('invalid rows accepted')
  except ValueError:pass
 for v in ('FAILED_CONTROL','UNPOWERED_RUNTIME'):
  obj,table=status(v,[]);assert obj=={'status':v,'summary':None} and v in table
run('boundaries',preflight);run('graph',graph_tests)
for args in [('constant',[50,50,50,50,50],[0,0,0,0],None),('increasing',[50,51,52,53,54],[1,1,1,1],None),('decreasing',[54,53,52,51,50],[-1,-1,-1,-1],None),('one_reversal',[50,51,52,51,50],[1,1,-1,-1],3)]:run(args[0],lambda args=args:instrument(*args))
rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not errors else 'FAIL','cases':cases,'errors':errors};(D/'REHEARSAL_CHECKPOINT.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec),flush=True)
if errors:raise SystemExit(1)
