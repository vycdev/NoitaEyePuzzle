print('796_PILOT_ENTRY',flush=True)
from base796 import *
from production796 import *
from independent796 import *
from sourcecheck796 import rebuild

def base():
 pt=[[100000+i*1000+t for t in range(n)] for i,n in enumerate(L)]
 for t in range(max(OPEN)+1):
  seen=set()
  for i in range(9):
   if i in seen:continue
   group=[j for j in range(i,9) if j==i or PREFIX[list(itertools.combinations(range(9),2)).index((i,j))]>t]
   for j in group:pt[j][t]=10000+t*10+i;seen.add(j)
 assert opening(pt)==PREFIX;return pt

def insert(pt,members,starts,text,donor=None):
 plan=[]
 for i,a in zip(members,starts):
  n=min(len(text),len(pt[i])-a);pt[i][a:a+n]=text[:n];plan.append(dict(body=i,start=a,end=a+len(text),donor=donor,kind='supplied-donor',text=text))
 return plan

def fixture(law,pt,plan=None,traces=None,trial=796000000):
 return dict(law=law,trial=trial,book=1400,language='en',pt=pt,plan=plan or [],passageTrace=traces or [],source_hash=digest(pt))

def plant():
 pt=base();plan=[];traces=[]
 for k,(members,starts) in enumerate([([0,1,2],[30,33,36]),([3,4,5],[15,18,21]),([6,7,8],[26,29,32]),([0,3,6],[65,60,66])]):
  plan+=insert(pt,members,starts,list(range(500000+k*100,500029+k*100)),k);traces.append(dict(at=500000+k*100,end=500029+k*100))
 return fixture(SELECTED[0],pt,plan,traces)

def bad_fixture():
 pt=base();insert(pt,[0,1],[65,65],list(range(900000,900024)));return fixture('BASELINE',pt)

def acceptance_fixture(dependent):
 target=plant();plain=fixture(SELECTED[0],base());bad=bad_fixture();proposals=[];measurements=[]
 for n in range(8):
  a=n%4<2;legal=a if dependent else n%2==0;parts={LAWS[0]:fixture(LAWS[0],base()) if legal else bad,LAWS[1]:target if a else plain,LAWS[2]:fixture(LAWS[2],base()) if legal else bad}
  badlaws=[]
  for law,q in parts.items():
   m=measure(dict(q,law=law,trial=796000000+n));m.update(slot=0,ordinal=n,attempt=0);measurements.append(m)
   if m['bad']:badlaws.append(law)
  proposals.append(dict(slot=0,ordinal=n,attempt=0,trial=796000000+n,book=1400,language='en',bad_laws=badlaws,retained=not badlaws))
 return proposals,measurements

def full_chain(name,props,measurements,donors,folder):
 folder.mkdir(parents=True,exist_ok=False)
 with (folder/'serialized.jsonl').open('w') as f:
  for r in measurements:f.write(canon(r)+'\n')
 joined=join(props,list(rows(folder/'serialized.jsonl')));summary=aggregate(joined);ind=ind_aggregate(joined);assert summary==ind
 save('summary.json',summary,folder);reread=read(folder/'summary.json');assert summary==reread
 for kind in ['FILTER','PATTERN','RATIO','DONOR']:
  value=donors if kind=='DONOR' else reread;text=render(kind,value);path=folder/(kind+'.md');path.write_text(text);validate_render(kind,path.read_text(),value if kind=='DONOR' else ind)
 result=finalizer(dict(**{'pass':True},late=False),summary,donors);save('decision.json',result,folder);assert read(folder/'decision.json')==result
 return joined,summary

def run():
 clock('stage0_pilot_before');assert read(D/'WATCH_CONTROL.json')['pass'];t0=time.monotonic();faults=[];checks=0
 # Actual historical extraction/import locators -> regeneration -> observer ->
 # proposal join -> finalizer -> JSON -> every rendered parser -> validator.
 props=read(G/'pilot_proposals.json');ms=[];actual_start=time.monotonic()
 for row in rows(G/'pilot_sources.jsonl'):
  q,j=row['source'],row['job'];m=measure(q);assert check_measure(q,m);checks+=1
  if q['law'] in SELECTED:assert rebuild(q)
  m.update({k:j[k] for k in ['slot','ordinal','attempt']});ms.append(m)
 actual_elapsed=time.monotonic()-actual_start
 # Donor fixture traverses all graph and donor table consumers.
 graph_start=time.monotonic();p=plant();assert all(event(observe(p['pt'],s),s) for s in [0,3]);attrs=[attribute(p,s) for s in [0,3]]
 for a in attrs:check_attribution(p,a)
 graph_elapsed=time.monotonic()-graph_start
 donors=donor_aggregate([dict(law=p['law'],language=p['language'],book=p['book'],attribution=attrs)])
 full_chain('historical',props,ms,donors,G/'pilot_historical')
 effects={}
 for name,dependent in [('dependent',True),('independent',False)]:
  props,ms=acceptance_fixture(dependent);joined,summary=full_chain(name,props,ms,donors,G/('pilot_'+name))
  g=summary['groups'];local=g[SELECTED[0]+'/all/local'];retained=g[SELECTED[0]+'/all/joint'];discard=g[SELECTED[0]+'/all/companion_discard']
  assert [local['n'],local['A0'],local['A3']]==[8,4,4]
  want=[4,4,4,4,0,0] if dependent else [4,2,2,4,2,2]
  assert [retained['n'],retained['A0'],retained['A3'],discard['n'],discard['A0'],discard['A3']]==want
  effects[name]=dict(local=local,retained=retained,discard=discard,rate_ratio=summary['ratios'][SELECTED[0]+'/all'])
  assert summary==ind_aggregate(joined)
  # Wrong rendered numeric/identity consumer, every final table column.
  for kind in SCHEMAS:
   value=donors if kind=='DONOR' else summary;text=render(kind,value)
   for column in range(len(SCHEMAS[kind])):
    lines=text.splitlines();r=lines[2].strip('|').split('|');r[column]=str(int(r[column])+1) if r[column].lstrip('-').isdigit() else r[column]+'_wrong';lines[2]='|'+'|'.join(r)+'|'
    try:validate_render(kind,'\n'.join(lines)+'\n',value)
    except AssertionError:faults.append(name+'/'+kind+'/'+str(column))
  # Actual attempts=1 is orthogonal to outer filtering.
  claims=dict(zero_filter_cost=0.0,multiplied_joint=.25)
  assert -math.log2(sum(not p['bad_laws'] for p in props)/len(props))!=claims['zero_filter_cost'];faults.append(name+'/attempts1_zero_cost')
  if dependent:assert sum(not p['bad_laws'] for p in props)/len(props)!=claims['multiplied_joint'];faults.append('dependent/marginal_product')
  try:assert aggregate([p for p in joined if not p['bad_laws']])==summary
  except AssertionError:faults.append(name+'/drop_companion_rejects')
  missing=ms[1:];miss_join=join(props,missing);miss_summary=aggregate(miss_join);assert miss_summary==ind_aggregate(miss_join) and miss_summary['missing']==1
  faulty=json.loads(canon(miss_summary));faulty['missing']=0
  try:assert faulty==ind_aggregate(miss_join)
  except AssertionError:faults.append(name+'/missing_as_zero')
  full_chain(name+'_missing',props,missing,donors,G/('pilot_'+name+'_missing'))
  try:join(props,ms+ms[:1])
  except AssertionError:faults.append(name+'/duplicate_identity')
 # Locally illegal fixture retained in actual production joins.
 props,ms=acceptance_fixture(True);ms[1]=dict(ms[1],bad=True,bad_runs=[[0,1,65]]);props[0]=dict(props[0],bad_laws=sorted(LAWS),retained=False)
 # It is an explicit acceptance-identity fixture; raw-source consistency was
 # already independently checked above, and the illegal packet is used here.
 bad=bad_fixture()
 for idx,law in enumerate(LAWS):
  m=measure(dict(bad,law=law,trial=props[0]['trial']));m.update(slot=0,ordinal=0,attempt=0);ms[idx]=m
 full_chain('illegal',props,ms,donors,G/'pilot_illegal')
 # Exact eligibility boundaries and literal classes versus donor degree.
 geom=[]
 for n in [23,24,26,27]:
  pt=base();plan=insert(pt,[0,1],[30,35],list(range(700000,700000+n)),0);q=fixture(SELECTED[0],pt,plan,[dict(at=700000,end=700000+n)])
  for s in [0,3]:
   a=attribute(q,s);check_attribution(q,a);checks+=1;assert a['forced']['J']==(n-s if n>=24+s else 0);geom.append(dict(n=n,s=s,J=a['forced']['J']))
 wrong=dict(geom[-3]);wrong['J']=23
 try:assert wrong==geom[-3]
 except AssertionError:faults.append('s3_26_27_eligibility')
 # Two independent donors contain the same book passage; their literal join
 # produces six-member classes while each donor has degree three.
 pt=base();plan=insert(pt,[0,1,2],[30,33,36],list(range(800000,800032)),0)+insert(pt,[3,4,5],[20,23,26],list(range(800000,800032)),1)
 q=fixture(SELECTED[0],pt,plan,[dict(at=10,end=42),dict(at=10,end=42)]);a=attribute(q,0);assert a['full']['largest']==6 and a['forced']['largest']==3;check_attribution(q,a)
 faulty=json.loads(canon(a));faulty['full']['largest']=3
 try:check_attribution(q,faulty)
 except AssertionError:faults.append('donor_count_as_literal_class')
 # All join categories, clipping, last-write overwrite and zero-offset loss
 # traverse the same attribution and independent validator before census.
 geometry_categories=[]
 for kind in ['periodic','other','clipped_overwrite','zero_offset']:
  pt=base();plan=[];traces=[]
  if kind=='periodic':
   plan=insert(pt,[0,1],[30,35],[7,8,9]*12,0);traces=[dict(at=0,end=36)]
  elif kind=='other':insert(pt,range(6),[30+3*i for i in range(6)],list(range(850000,850032)))
  elif kind=='clipped_overwrite':
   plan=insert(pt,[0,1,2],[70,75,80],list(range(860000,860040)),0);traces=[dict(at=0,end=40)]
   plan+=insert(pt,[1],[90],list(range(870000,870010)))
  else:plan=insert(pt,[0,1],[30,30],list(range(880000,880032)),0);traces=[dict(at=0,end=32)]
  q=fixture(SELECTED[0],pt,plan,traces)
  for s in [0,3]:
   a=attribute(q,s);check_attribution(q,a);geometry_categories.append(dict(kind=kind,s=s,edges=a['edge_counts'],loss=a['loss']))
 # Same793 matched-structure residual involution, enumerated rather than mixed.
 pt=base();plan=insert(pt,[0,1],[28,29],list(range(950000,950024)),0)
 insert(pt,range(2,8),[40+4*i for i in range(6)],list(range(960000,960028)))
 insert(pt,[0,1],[67,67],list(range(970000,970024)))
 swaps=[(i,40+4*(i-2)+14,L[i]-1) for i in range(2,8)]+[(0,79,96),(1,79,100)]
 protected={(o['body'],t) for o in plan for t in range(o['start'],o['end'])}
 def T(source):
  out=[p[:] for p in source]
  for i,a,b in swaps:
   assert a>OPEN[i] and b>OPEN[i] and (i,a) not in protected and (i,b) not in protected
   out[i][a],out[i][b]=out[i][b],out[i][a]
  return out
 null=T(pt);assert T(null)==pt and opening(pt)==opening(null)==PREFIX
 assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(pt,null))
 assert all(pt[i][t]==null[i][t] for i,t in protected)
 states=[]
 for n,state in enumerate([pt,null]):
  q=fixture(SELECTED[0],state,plan,[dict(at=0,end=24)],796000100+n);m=measure(q);check_measure(q,m);states.append(dict(hash=digest(state),effect=m['s0']['largest']>5 or m['bad'],s0=m['s0'],s3=m['s3']))
 assert [s['effect'] for s in states]==[True,False]
 save('RESIDUAL_STATES.json',dict(states=states,swaps=swaps,states_enumerated=2,rejections=0,no_move_probability=[1,2],mixing_claim=False,uniform_packet_claim=False))
 # Finalizer first-match precedence through serialized actual consumer.
 labels=[]
 for flags,want in [({},'ATTRIBUTION_COMPLETE'),({'incomplete':True},'INPUT_LIMITED/INCOMPLETE'),({'late':True,'incomplete':True},'CONTROL_ORDER_MISSED'),({'failed':True,'late':True,'incomplete':True},'FAILED_CONTROL')]:assert label(json.loads(canon(flags)))==want;labels.append(want)
 assert len(faults)==79,len(faults)
 node_watch=read(G/'pilot_node_unique_0.watch.json')
 forecast=(node_watch['wall_seconds']/len(ms))*33052+(actual_elapsed/15)*28956+(graph_elapsed)*4096
 # Conservative measured pilot extrapolation includes repeated book/import
 # startup; the three scientific stages must fit before delivery reserve.
 remaining=9300-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 assert forecast<remaining,('pilot budget forecast does not fit',forecast,remaining)
 result=dict(**{'pass':True},late=False,actual_replay_sources=checks,dependent_exact_effect=effects['dependent'],independent_exact_effect=effects['independent'],faulty_consumers_rejected=faults,geometry=geom,geometry_categories=geometry_categories,labels=labels,pilot_wall_seconds=time.monotonic()-t0,finite_acceptance_sample=8,budget_forecast_seconds=forecast,budget_available_seconds=remaining,actual_source_seconds=actual_elapsed,graph_pair_seconds=graph_elapsed,control_order='BEFORE_CENSUS',historical_labels_unchanged=True,clock=clock('stage0_pilot_after'))
 save('PILOT.json',result)
 files=['base796.py','prepare796.py','runner796.cjs','node796.py','production796.py','observer796.py','independent796.py','main796.py','pilot796.py','validate796.py','sourcecheck796.py','books796.py']
 save('FREEZE.json',dict(census_not_started=True,files={n:sha(D/n) for n in files},source_core=sha(G/'source_core796.cjs'),identities='proposal=(slot,ordinal,attempt,trial), source=(proposal,law,source hash); local=own no24; joint=all baseline/circulation/record no24; missing is UNKNOWN',A='793 M>=12,largest<=5,327<=R+dr<=399,100<=J+dj<=122; dr,dj=(20,5)/(22,7)',opening='shifted graph excludes every zero offset; no24 starts strictly after first fork; original run>=24+s then trim s',donor='last-write plan tags, clipped spans, donor-relative and normalized-book coordinates; donor degree is not literal class size',outputs=['FILTER_SUMMARY.json','FILTER_TABLE.md','PATTERN_TABLE.md','RATIO_TABLE.md','DONOR_SUMMARY.json','DONOR_TABLE.md','VALIDATION.json','DECISION.json'],labels=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE','ATTRIBUTION_COMPLETE'],pilot_pass=True,clock=clock('production_chain_frozen')))
if __name__=='__main__':run()
