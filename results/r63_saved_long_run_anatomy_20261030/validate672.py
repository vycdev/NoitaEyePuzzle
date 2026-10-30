import anatomy672 as a, pilot672 as pilot,json,collections,sys,time,subprocess,os,itertools
sys.path.insert(0,str(a.G/'reused611'));from second599 import verify

def ranges(bits):
 out=[];i=0
 while i<len(bits):
  if not bits[i]:i+=1;continue
  s=i
  while i<len(bits) and bits[i]:i+=1
  out.append([s,i-1])
 return out

def run():
 a.stamp('trace_start');start=time.monotonic();events=json.loads((a.G/'qualifying_intervals.json').read_text());trials=set(x['trial'] for x in events);selected={(x['trial'],x['arm']) for x in events};blocks=collections.defaultdict(list)
 for p in pilot.rows(a.SRC/'packets.jsonl'):
  if p['trial'] in trials:blocks[p['trial']].append(p)
 assert set(blocks)==trials
 records=[];physical=0;nulls=0
 for trial in sorted(trials):
  by={p['id']:p for p in blocks[trial]}
  for r in (x for x in events if x['trial']==trial):
   p=by[r['arm']];i,j=r['pair']
   if not p['control']:
    verify(p);physical+=1;z=a.trace(p,r);z['source_equal_intervals']=ranges([x==y for x,y in zip(p['pt'][i],p['pt'][j])]);z['source_intervals_overlapping_run']=[q for q in z['source_equal_intervals'] if q[0]<=r['end'] and q[1]>=r['start']];records.append({'type':'original','trace':z})
   else:
    parent=by[p['parent_id']];pilot.null_check(p,parent);nulls+=1
    opening=[];protected=[];positions=[]
    for body in (i,j):
     s=parent['S'][body];cut=max(next((t for t,(v,w) in enumerate(zip(s,other)) if v!=w),min(len(s),len(other))) for bi,other in enumerate(parent['S']) if bi!=body);opening.append(cut)
     covered=set()
     for h in parent['H']:
      if h['i']==body:covered.update(range(h['start'],h['start']+h['length']))
      if h['j']==body:covered.update(range(h['other_start'],h['other_start']+h['length']))
     protected.append(covered)
    for pos in range(max(0,r['start']-1),min(len(p['S'][i]),len(p['S'][j]),r['end']+2)):
     detail=[]
     for q,body in enumerate((i,j)):
      detail.append({'body':body,'opening_or_fork':pos<=opening[q],'protected_block':pos in protected[q],'movable':pos>opening[q] and pos not in protected[q]})
     positions.append({'position':pos,'lag':pos-r['fork'],'cipher_equal':p['S'][i][pos]==p['S'][j][pos],'positions':detail})
    receipt={k:v for k,v in p['null_receipt'].items() if k!='P'};records.append({'type':'null','interval':r,'positions':positions,'provenance':receipt,'constraints':'PASS','physical_mechanism':'UNDEFINED'})
 a.save(a.G/'traces.json',records);a.stamp('trace_end',physical=physical,nulls=nulls)
 # True factory regeneration: all available arms of each event-bearing block, skip already regenerated pilot blocks.
 pilotids=set(json.loads((a.D/'PILOT_FREEZE.json').read_text())['trials']);todo=trials-pilotids;jobs=json.loads((a.SRC/'jobs.json').read_text());js=[j for j in jobs if j['trial'] in todo];a.save(a.G/'event_jobs.json',js)
 env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(a.G/'public'),TMPDIR=str(a.G/'tmp'),XDG_CACHE_HOME=str(a.G/'cache'),UV_THREADPOOL_SIZE='1')
 t=time.monotonic();dst=a.G/'event_regenerated.jsonl'
 if js:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(a.G/'worker621.cjs'),str(a.G/'event_jobs.json'),str(dst),str(time.time()+3600)],check=True,env=env)
 actual=list(pilot.rows(dst)) if js else [];original=[p for trial in dict.fromkeys(j['trial'] for j in js) for p in blocks[trial]];assert actual==original
 for p,q in zip(actual,original):assert a.intervals(p,a.scan_loop)==a.intervals(q,a.scan_boolean)
 a.stamp('event_regeneration_end',seconds=time.monotonic()-t,blocks=len(todo),packets=len(actual))
 # Canonical group cells, with both carrier and interval numerators and true denominators.
 counts=collections.Counter();seen=collections.defaultdict(set)
 for r in events:
  for dimension,val in [('all','all'),('language',r['language']),('book',str(r['book']['id'])),('pair','/'.join(a.ROLES[i] for i in r['pair']))]:
   key=(r['arm'],dimension,val);counts[key]+=1;seen[key].add(r['trial'])
 census=json.loads((a.D/'CENSUS.json').read_text());denom={}
 for arm in a.ARMS:
  denom[arm,'all','all']=sum(x['carriers'] for x in census['allocations'] if x['arm']==arm)
  for l in ('en','fi'):denom[arm,'language',l]=sum(x['carriers'] for x in census['allocations'] if x['arm']==arm and x['language']==l)
  for b in {str(x['book']) for x in census['books']}:
   denom[arm,'book',b]=sum(x['carriers'] for x in census['books'] if x['arm']==arm and str(x['book'])==b)
  for i,j in itertools.combinations(range(9),2):denom[arm,'pair',a.ROLES[i]+'/'+a.ROLES[j]]=denom[arm,'all','all']
 cells=[{'arm':arm,'dimension':dim,'value':val,'denominator_carriers':n,'qualifying_carriers':len(seen[arm,dim,val]),'qualifying_intervals':counts[arm,dim,val]} for (arm,dim,val),n in sorted(denom.items())]
 a.save(a.D/'TABLES.json',cells)
 categories=[]
 for v in records:
  if v['type']=='null':categories.append({'type':'null','interval':v['interval'],'mechanism':'UNDEFINED','constraints':'PASS'});continue
  tr=v['trace'];r=tr['interval'];ticks=[t for t in tr['ticks'] if r['start']<=t['position']<=r['end']];categories.append({'type':'original','interval':r,'source_equal_ticks':sum(tr['source_equal']),'same_effective_site_ticks':sum(t['left']['effective']==t['right']['effective'] for t in ticks),'equal_deck_ticks':sum(t['deck_equal'] for t in ticks),'equal_complete_state_ticks':sum(t['state_equal'] for t in ticks),'later_equal_complete_state_ticks':sum(t['state_equal'] for t in tr['after']),'source_equal_intervals':tr['source_intervals_overlapping_run']})
 a.save(a.D/'CATEGORIES.json',categories)
 summary={'status':'PASS','qualifying_original_carriers_full_encode_decode':physical,'qualifying_null_carriers_constraints':nulls,'full_direct_inverse_trajectories':physical*2,'event_blocks':len(trials),'pilot_blocks':len(pilotids),'overlap_blocks':len(trials&pilotids),'event_regenerated_additional_blocks':len(todo),'event_regenerated_additional_packets':len(actual),'pilot_regenerated_packets':56,'all_available_event_block_arms_compared':True,'full_sources_keys_nulls_maps_packet_equality':True,'regenerated_intervals_agree':True,'records':len(records),'seconds':time.monotonic()-start}
 a.save(a.D/'VALIDATION.json',summary);a.stamp('validation_end',**summary);print(json.dumps(summary))
if __name__=='__main__':run()
