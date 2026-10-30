"""Planned-allocation mathematical instruments, independent full report reconstruction."""
from runtime727 import *
import copy,itertools,inspect,math
import measure727 as M
from report727 import reports,render,validate
from rebuild727 import rebuild,markdown
clock('allocation_instruments_before')
def signal(high):
 S=[[(7*i+3*t)%83 for t in range(n)] for i,n in enumerate(M.LENGTHS)]
 for s in S:s[0]=82
 events=[(1,0,2),(1,1,3),(1,4,5),(3,0,3),(3,1,4),(3,6,7)]
 for lag,pairs in [(5,[(2,3),(4,5)]),(6,[(2,4),(3,6)]),(7,[(2,5),(3,7)]),(8,[(2,6),(3,8)])]:events.extend((lag,i,j) for i,j in pairs)
 if high:
  events.extend((lag,0,1) for lag in range(10,23))
  for lag in range(23,32):events.extend((lag,i,j) for i,j in ([(2,3),(4,5)] if lag%2 else [(2,4),(3,6)]))
 else:events=events[:10]
 for lag,i,j in events:S[j][lag+1]=S[i][lag+1]
 r=M.returns(S)
 # Graph component instrument with actual position edges:81triples+30quadruples.
 sizes=[3]*81+[4]*30 if high else [3]*100;H=[];p=0
 for n in sizes:
  pts=[((p+j)%9,(p+j)//9) for j in range(n)];p+=n
  for a,b in zip(pts,pts[1:]):H.append(dict(i=a[0],j=b[0],start=a[1],other_start=b[1],length=1))
 g=M.graph(H);f=dict(passages=18 if high else 17,extras=13 if high else 12,closures=69 if high else 68,closure_status='AT_LEAST' if high else 'EXACT',noncommuting=119 if high else 118,triangle_agreements=25 if high else 24,triangle_failures=0,doubles=0);v=M.qualify(f,r,g)
 z=dict(status='ok',**g,**f,**v,**r,passage_lengths=[24]*(18 if high else 17))
 for pre,name in (('p','primary'),('f','full_body')):
  for k in ('run8','run13','confined8','confined13'):z[pre+'_'+k]=r[name][k]
 assert z['S2']==(45 if high else 10) and z['corner']==high and z['E']==high
 assert z['p_confined13']==high
 return z
lo,hi=signal(False),signal(True)
# Five-floor primitives are explicit mathematical inputs, not claimed legal canonical packets.
save(D/'INSTRUMENT_DEFINITIONS.json',dict(type='mathematical reporting sensitivity only; not legal factory plants or rare-event power',allocation='actual2048/512',high=dict(floors={k:hi[k] for k in M.FLOORS},R=hi['R'],J=hi['J'],M=hi['M'],S2=hi['S2'],primary=hi['primary']),low=dict(floors={k:lo[k] for k in M.FLOORS},R=lo['R'],J=lo['J'],M=lo['M'],S2=lo['S2']),zero='alternating low/high wholeblocks, allfourarms identical',effect='WF11 high in everyblock; K0andbothnulls alternatinglow/high; coherent predicates+map+return/confinement changes'))
def make(effect):
 rows=[];null=set(A['null_subset'])
 for i,t in enumerate(A['main']):
  base=hi if i%2 else lo
  for arm in ('WF11','WF11_NULL','K0','K0_NULL') if t in null else ('WF11','K0'):
   z=(hi if effect and arm=='WF11' else base).copy();z.update(trial=t,id=arm,language='en' if t%9<3 else 'fi',book={'id':'instrument-book-'+str(t%9),'language':'en' if t%9<3 else 'fi','start':t*37+i});rows.append(z)
 return rows
receipts=[];timings={}
for label,effect in [('identical',False),('planted',True)]:
 rows=make(effect);validate(rows,A);t=time.monotonic();z=reports(rows,A);primary_s=time.monotonic()-t;assert len(z['strata'])==18 and sum(x['blocks'] for x in z['strata'])==2048;save(G/(label+'_SUMMARY.json'),z);text=render(z);(G/(label+'_TABLES.md')).write_text(text);clock(label+'_primary_report_checkpoint');t=time.monotonic();other=rebuild(rows,A);assert z==other,'independent report numerical disagreement';assert text==markdown(other),'independent Markdown mismatch';timings[label]=dict(primary=primary_s,rebuild=time.monotonic()-t)
 for lang in ('all','en','fi'):
  for field in ('joint','corner','Q','E','p_run13','p_confined13','S2','R','J','M'):
   c=z['contrasts']['WF11-K0/'+lang]['metrics'][field]
   if not effect:assert c['point']==0 and c['bootstrap95']==[0,0],(field,c)
   else:assert c['point']>0 and 0<c['bootstrap95'][0]<c['point']<c['bootstrap95'][1],(field,c)
 for key,c in z['contrasts'].items():
  if key.startswith('K0-own_null'):
   for field in ('joint','corner','Q','E','p_run13','p_confined13','S2','R','J','M'):assert c['metrics'][field]['point']==0 and c['metrics'][field]['bootstrap95']==[0,0]
 if not effect:
  for entry in z['contrasts'].values():
   for field,c in entry['metrics'].items():
    assert c['point'] is None or c['point']==0,(field,c)
    assert c['bootstrap95']==[None,None] or c['bootstrap95']==[0,0],(field,c)
 if effect:
  assert z['summaries']['WF11/all/all']['corner']['count']==2048 and z['summaries']['K0/all/all']['corner']['count']==1024
  assert z['summaries']['WF11/all/all']['p_confined13']['count']==2048
  # Real serializer, report reconstruction and renderer corruption paths.
  serial=json.loads(json.dumps(z));assert serial==other
  serial['summaries']['WF11/all/all']['E']['count']-=1;assert serial!=other;receipts.append('real_JSON_consumer_detects_changed_E')
  source=inspect.getsource(render);ns=dict(render.__globals__);exec(source.replace("'p_run13','p_confined13'","'f_run13','f_confined13'").replace("str(r['observed'])+'/'+str(r['allocated'])","str(r['observed']+1)+'/'+str(r['allocated'])"),ns);assert ns['render'](z)!=markdown(other);receipts.append('actual_Markdown_renderer_wrong_denominator_rejected')
 clock(label+'_independent_report_checkpoint')
# The actual book-key fault must reject perwindowmetadata, never produce singletonstrata.
rows=make(True);ns=dict(reports.__globals__);ns['book_identity']=lambda r:r['book'];exec(inspect.getsource(reports),ns)
try:ns['reports'](rows,A,draws=20)
except AssertionError:receipts.append('ACTUAL_full_report_window_metadata_bookstrata_rejected')
else:raise AssertionError('windowmetadata stratification was not rejected')
# Faulty bootstrap resamples each arm through a shifted block matrix; zero effect must catch it.
rows=make(False);source=inspect.getsource(reports);ns=dict(reports.__globals__);assert 'weights@np.asarray(data)' in source;exec(source.replace('weights@np.asarray(data)','(np.roll(weights,1,axis=1) if arm==left else weights)@np.asarray(data)'),ns);bad=ns['reports'](rows,A,draws=20);assert bad['contrasts']['WF11-K0/all']['metrics']['corner']['bootstrap95']!=[0,0];receipts.append('actual_arm_independent_bootstrap_rejected')
# Instrument non-numerical carriers retain all512matchedblocks and 1024nullattempts.
assert len(rows)==5120 and len(A['null_subset'])==512
save(D/'INSTRUMENTS.json',dict(status='PASS',before_pilot=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),blocks=2048,originals=4096,null_attempts=1024,resamples_per_report=2000,languages=['en','fi'],books=9,zero_effect='allreporteddefinedpaired contrasts exactzero including bootstrap endpoints',planted_effect='joint/corner/Q/E/map/S2/onepair13 confinement detected pooled andeachlanguage',report_json_markdown='independent exact reconstruction after10decimal serialization',timings=timings,rejections=receipts,book_strata=18,book_identity='stableid+language;perwindowstartvariesineveryfixtureblock andisignored;allnonzeroplantedCIsmustnondegenerate',limitations='mathematicalcoherent sufficientstatistics;fivefloorvalues primitives not legalpackets; not naturalrareeventpower',total_seconds=sum(sum(v.values()) for v in timings.values())))
clock('instruments_checkpoint');print('PASS plannedallocation instruments',json.dumps(timings),flush=True)
