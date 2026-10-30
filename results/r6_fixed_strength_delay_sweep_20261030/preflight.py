import sys,json,copy,time,pathlib,datetime,hashlib
import codec,reducer,report,slow_discovery
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';start=time.monotonic()
ps=[json.loads(x) for x in (G/'controls/packets_final.jsonl').read_text().splitlines()]; assert len(ps)==12
chars=0
for p in ps:
 chars+=codec.verify(p);r=reducer.score(p);assert not r['doubles'];assert slow_discovery.slow_detect(p['S'])==p['H']
 # Recount via position-first iteration, separate from reducer's pair-first iteration.
 h=[0]*64;o=[0]*64
 for lag in range(1,65):
  for i in range(9):
   for j in range(i):
    a,b=p['S'][i],p['S'][j];d=0
    while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
    if 0<d and d+lag<min(len(a),len(b)):o[lag-1]+=1;h[lag-1]+=a[d+lag]==b[d+lag]
 assert (h,o)==(r['lag_counts'],r['opportunities'])
sens=json.loads((G/'controls/sensitivity.json').read_text())
for p in sens:chars+=codec.verify(p);assert slow_discovery.slow_detect(p['S'])==p['H'];reducer.score(p)
tri=json.loads((G/'controls/triangles.json').read_text());tr=[]
for x in tri:
 assert slow_discovery.slow_detect(x['S'])==x['H'];z=reducer.graph(x['S'],x['H']);assert z['triangle_agreements']==x['n'] and z['hits']['triangle_agreements']==(x['n']>=25);tr.append(z['triangle_agreements'])
h=copy.deepcopy(tri[1]['H']);h[0]['arrows'][0][1],h[0]['arrows'][1][1]=h[0]['arrows'][1][1],h[0]['arrows'][0][1];bad=reducer.graph(tri[1]['S'],h);assert bad['triangle_failures'] and not bad['hits']['triangle_agreements']
u=reducer.graph(tri[1]['S'],tri[1]['H'],cap=0);assert u['closure_status']=='UNKNOWN' and not u['hits']['closures']
zero=reducer.score({'S':[[0] for _ in range(9)],'H':[],'id':'K0','trial':0,'language':'en','book':'zero'});assert zero['E8'] is None and zero['occupancy_1_4'] is None and not zero['corner']
base=reducer.score(ps[0]);cases={}
for case in ('shift','zero','reversal'):
 rs=[]
 for t in range(64):
  for j,a in enumerate(report.ARMS):
   r=copy.deepcopy(base);r.update(id=a,trial=t,language='en' if t%2==0 else 'fi',book='test',S2=(100+j if case=='shift' else 100 if case=='zero' else 100+(-j if j%2 else j)),E8=.5,joint=False,corner=False);rs.append(r)
 c=report.contrasts(rs,rep=1000);s=report.summarize(rs);js,md=report.render_status('OK',rs);assert json.loads(js)['summary']==s and all(a in md for a in report.ARMS)
 if case=='shift':assert c['contrasts']['R_6_2 minus R_6_1']['S2']['interval95']==[1.,1.]
 if case=='zero':assert c['contrasts']['R_6_2 minus R_6_1']['S2']['interval95']==[0.,0.]
 if case=='reversal':assert c['contrasts']['R_6_2 minus R_6_1']['S2']['mean']>0 and c['contrasts']['R_6_3 minus R_6_2']['S2']['mean']<0
 cases[case]='PASS'
for status in ('EMPTY','MISSING','FAILED_CONTROL','UNPOWERED_RUNTIME'):
 js,md=report.render_status(status,[]);assert json.loads(js)['status']==status and status in md
# Full final consumers accept and preserve zero-opportunity and missing arms.
assert report.summarize([zero])['R_6_5']['all']['status']=='MISSING'
receipt={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'physical_characters':chars,'physical_packets':len(ps)+len(sens),'sensitive_bodies':9,'independent_slow_discovery':len(ps)+len(sens)+2,'triangle_thresholds':tr,'conflict_injected_after_real_discovery':bad['triangle_failures'],'closure_unknown':u['closure_status'],'zero_opportunity':'PASS','report_scenarios':cases,'status_scenarios':['EMPTY','MISSING','FAILED_CONTROL','UNPOWERED_RUNTIME'],'scope':'Triangle conflict is a deliberately corrupted discovered map: maps from physically aligned valid passages compose consistently. No fabricated map presented as physical discovery.'}
(D/'PREFLIGHT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
