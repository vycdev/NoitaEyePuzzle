"""Serialized census consumer used by both controls and the repeated census."""
import json,pathlib,collections,itertools
ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
ARMS=['R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0']
def render(cats):
 out=['|Arm|Trial|Language|Book|Pair|Fork|Interval|Source equal|Same effective site|Equal deck|Equal full state|','|---|---:|---|---:|---|---:|---|---:|---:|---:|---:|']
 for c in cats:
  r=c['interval'];v=[r['arm'],str(r['trial']),r['language'],str(r['book']['id']),'/'.join(ROLES[x] for x in r['pair']),str(r['fork']),f"{r['start']}–{r['end']}"]
  v+=['undefined']*4 if c['type']=='null' else [str(c[x]) for x in ('source_equal_ticks','same_effective_site_ticks','equal_deck_ticks','equal_complete_state_ticks')];out.append('|'+'|'.join(v)+'|')
 return '\n'.join(out)+'\n'
def consume(census,intervals,traces,control=True,budget=True,expected=None):
 if not control:return {'status':'FAIL'}
 if not budget:return {'status':'UNPOWERED_RUNTIME'}
 if any(not p.exists() for p in (census,intervals,traces)):return {'status':'MISSING'}
 try:
  c=json.loads(census.read_text());ts=json.loads(traces.read_text());events=[];n=0
  with intervals.open() as f:
   for line in f:
    r=json.loads(line);n+=1
    if r['length'] != r['end']-r['start']+1:raise ValueError('bad length')
    if r['length']>=13:events.append(r)
  if n!=c['all_maximal_intervals']:raise ValueError('interval count')
  keys=lambda r:(r['trial'],r['arm'],tuple(r['pair']),r['start'],r['end'])
  eventkeys=collections.Counter(keys(r) for r in events); tracekeys=collections.Counter(keys(t['interval'] if t['type']=='null' else t['trace']['interval']) for t in ts)
  if eventkeys!=tracekeys:raise ValueError('trace/event mismatch')
  counts=collections.Counter(); carriers=collections.defaultdict(set)
  for r in events:
   for d,v in [('all','all'),('language',r['language']),('book',str(r['book']['id'])),('pair','/'.join(ROLES[i] for i in r['pair']))]:
    key=(r['arm'],d,v);counts[key]+=1;carriers[key].add(r['trial'])
  den={}
  for arm in ARMS:
   den[arm,'all','all']=sum(v['carriers'] for v in c['allocations'] if v['arm']==arm)
   for lang in ('en','fi'):den[arm,'language',lang]=sum(v['carriers'] for v in c['allocations'] if v['arm']==arm and v['language']==lang)
   for book in {str(v['book']) for v in c['books']}:den[arm,'book',book]=sum(v['carriers'] for v in c['books'] if v['arm']==arm and str(v['book'])==book)
   for i,j in itertools.combinations(range(9),2):den[arm,'pair',ROLES[i]+'/'+ROLES[j]]=den[arm,'all','all']
  cells=[{'arm':k[0],'dimension':k[1],'value':k[2],'denominator_carriers':v,'qualifying_carriers':len(carriers[k]),'qualifying_intervals':counts[k]} for k,v in sorted(den.items())]
  if any(v['qualifying_carriers']>v['denominator_carriers'] for v in cells):raise ValueError('denominator')
  categories=[]
  for z in ts:
   if z['type']=='null':
    if z.get('constraints')!='PASS' or z.get('physical_mechanism')!='UNDEFINED':raise ValueError('null constraint or mechanism')
    categories.append({'type':'null','interval':z['interval'],'mechanism':'UNDEFINED','constraints':'PASS'});continue
   if z['type']!='original':raise ValueError('type')
   tr=z['trace'];r=tr['interval'];q=[t for t in tr['ticks'] if r['start']<=t['position']<=r['end']]
   if len(q)!=r['length'] or not all(t['return_identity'] for t in q):raise ValueError('physical trace')
   categories.append({'type':'original','interval':r,'source_equal_ticks':sum(tr['source_equal']),'same_effective_site_ticks':sum(t['left']['effective']==t['right']['effective'] for t in q),'equal_deck_ticks':sum(t['deck_equal'] for t in q),'equal_complete_state_ticks':sum(t['state_equal'] for t in q),'later_equal_complete_state_ticks':sum(t['state_equal'] for t in tr['after']),'source_equal_intervals':tr['source_intervals_overlapping_run']})
  unique=len({(r['trial'],r['arm']) for r in events});num=len(events)
  if expected is not None and (unique,num)!=tuple(expected):raise ValueError('expected totals')
  return {'status':'PASS' if c['allocations'] else 'EMPTY','carriers':unique,'intervals':num,'cells':cells,'categories':categories,'markdown':render(categories)}
 except (ValueError,KeyError,TypeError,IndexError,json.JSONDecodeError) as e:return {'status':'DISCREPANCY','reason':str(e)}
def write(out,result):
 out.mkdir(parents=True,exist_ok=True)
 for name in ('cells','categories'):
  if name in result:(out/(name+'.json')).write_text(json.dumps(result[name],sort_keys=True,indent=2)+'\n')
 if 'markdown' in result:(out/'witnesses.md').write_text(result['markdown'])
 (out/'status.json').write_text(json.dumps({k:v for k,v in result.items() if k not in ('cells','categories','markdown')},sort_keys=True,indent=2)+'\n')
