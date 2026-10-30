"""Pre-cohort safety gate and serialized JSON/Markdown consumer, synthetic only."""
import argparse,datetime,json,math,pathlib
START=datetime.datetime.fromisoformat('2026-10-30T10:14:17+00:00')
CAP=10800;RESERVE=1200

def preflight(control_pass,model_certified,elapsed):
 if elapsed>=CAP-RESERVE:return {'status':'EXHAUSTED_BUDGET','generate':False}
 if not model_certified:return {'status':'MODEL_MISMATCH','generate':False}
 if not control_pass:return {'status':'FAILED_CONTROL','generate':False}
 return {'status':'READY','generate':True}
def exact(w,l):
 d=w+l
 return sum(math.comb(d,i) for i in range(w,d+1))/2**d if d else 1.0
def consume(text):
 packet=json.loads(text);rows=packet.get('rows',[])
 if packet.get('failure'):return {'verdict':'FAILED_CONTROL','n':len(rows)}
 if not rows:return {'verdict':'EMPTY','n':0}
 if any('R' not in row or 'K0' not in row for row in rows):return {'verdict':'MISSING_ARM','n':len(rows)}
 if any(any(row.get(k) is None for k in ('R','K0')) for row in rows):return {'verdict':'MISSING_ARM','n':len(rows)}
 if any(row.get('null') is None for row in rows):
  bounds={}
  for label in ('best','worst'):
   filled=[dict(row,null=(0 if label=='best' else 1) if row.get('null') is None else row['null']) for row in rows]
   w=sum(bool(row['R']) and not row['null'] for row in filled);l=sum(not row['R'] and bool(row['null']) for row in filled)
   bounds[label]={'wins':w,'losses':l,'p':exact(w,l),'difference':w-l}
  return {'verdict':'INCOMPLETE_NULL','n':len(rows),'bounds':bounds}
 tests=[]
 for arm in ('K0','null'):
  w=sum(bool(row['R']) and not row[arm] for row in rows);l=sum(not row['R'] and bool(row[arm]) for row in rows)
  tests.append({'arm':arm,'wins':w,'losses':l,'p':exact(w,l)})
 return {'verdict':'REBUILD_CONTRAST_REPLICATES' if all(x['p']<=.025 for x in tests) else 'CONTRAST_NOT_ESTABLISHED','n':len(rows),'tests':tests}
def markdown(out):
 rows=[f"Status: {out['verdict']}",f"Blocks: {out['n']}"]
 for t in out.get('tests',[]):rows.append(f"{t['arm']}: {t['wins']} wins, {t['losses']} losses, p={t['p']:.12g}")
 return '\n'.join(rows)+'\n'
def rehearsals():
 cases=[{'rows':[]},{'failure':True,'rows':[]},{'rows':[{'R':1}]},{'rows':[{'R':1,'K0':0}]},{'rows':[{'R':0,'K0':0,'null':0}]},{'rows':[{'R':1,'K0':0,'null':0} for _ in range(8)]}]
 outcomes=[consume(json.dumps(x)) for x in cases]
 assert [x['verdict'] for x in outcomes]==['EMPTY','FAILED_CONTROL','MISSING_ARM','INCOMPLETE_NULL','CONTRAST_NOT_ESTABLISHED','REBUILD_CONTRAST_REPLICATES']
 assert outcomes[-2]['tests'][0]['p']==1
 for x in outcomes:assert x['verdict'] in markdown(json.loads(json.dumps(x)))
 assert not preflight(False,True,0)['generate'] and not preflight(True,True,CAP)['generate'] and not preflight(True,False,0)['generate']
 return {'cases':outcomes,'preflight_failed_control':preflight(False,True,0),'preflight_exhausted':preflight(True,True,CAP),'preflight_model_mismatch':preflight(True,False,0),'generated_cohorts':0}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rehearse',action='store_true');args=p.parse_args()
 if args.rehearse:print(json.dumps(rehearsals(),indent=2))
 else:
  elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
  print(json.dumps(preflight(False,False,elapsed),indent=2))
