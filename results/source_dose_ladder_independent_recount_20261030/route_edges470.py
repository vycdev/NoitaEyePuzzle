#!/Users/vycdev/eyeloop/venv/bin/python
import copy,itertools,json,statistics,time
import recount as R
rows=[json.loads(x) for x in (R.G/'original'/'projection.jsonl').open()];rr=R.tally(rows)
def route(rows):
 curves={a:[] for a in R.ARMS};bounds={a:[0.,1.] for a in R.ARMS};steps={a:[] for a in R.ARMS}
 for k in range(6):
  for a in R.ARMS:
   q=[x for x in rows if x['stage']=='dose'+str(k) and x['id']==a];d=q[0]['dose'];expect=0 if k==0 else 1 if k==1 else sum(bounds[a])/2;assert d==expect
   med=statistics.median(x['S2'] for x in q);curves[a].append({'dose':d,'S2':med});steps[a].append([d,med])
   if k>=2:bounds[a][0 if med>67 else 1]=d
 ref=statistics.median(x['S2'] for x in rows if x['stage']=='dose0' and x['id']=='REFRAIN')
 return steps,R.select(curves,ref)
base=route(rr);changed=copy.deepcopy(rr)
for x in changed:x['E8']=123456.789
assert route(changed)==base
for x in changed:del x['E8']
assert route(changed)==base
# Distinct missing / zero hazard cases with valid serialized pooled bins.
def cell(event_early,risk_early,event_late,risk_late):
 q={'language':'en','S2':0,'E8':None,'joint':None,'events':[0]*64,'risk':[0]*64,'lag_counts':[0]*64,'opportunities':[0]*64}
 q['events'][0]=event_early;q['risk'][0]=risk_early;q['events'][4]=event_late;q['risk'][4]=risk_late
 return R.cell([q])['first_return']
assert cell(0,0,0,0)['H'] is None
assert cell(0,1,1,1)['H'] is None
assert cell(1,1,0,0)['H'] is None
assert cell(1,1,0,1)['H']==0
# Exhaustive four draws from a balanced two-value pool: 16 ordered samples.
med=[statistics.median(x) for x in itertools.product((0.,1.),repeat=4)];distribution={str(v):med.count(v) for v in sorted(set(med))}
assert distribution=={'0.0':5,'0.5':6,'1.0':5} and R.interval(med)==[0.,1.]
R.write(R.O/'ROUTE_EDGES.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'status':'PASS_POST_FREEZE','six_round_routes_unchanged_after_altered_then_removed_all_E8':True,'hazard_missing_zero_cases':4,'exact_ordered_median_pool':distribution,'route':base})
print('PASS: six-round E8 independence, four missing/zero cases, exact median pool')
