import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import pathlib,json,sys,time,datetime,subprocess,hashlib,copy,itertools,traceback
import sources,measures as M,verify,physical,report
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';START=1793355645 # 2026-10-30 10:20:45Z
BOOKS=json.loads((G/'books.json').read_text())
def save(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def ck(stage,**kw):
 now=time.time();left=10800-(now-START)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake_seconds':now-START,'remaining_cap_seconds':left,**kw})+'\n')
 if left<1200:raise TimeoutError('delivery reserve reached')
def jobs(base,n):
 nexts=[base+(r-base)%9 for r in range(9)];out=[]
 for i in range(n):
  r=(i//2)%3 if i%2==0 else 3+(i//2)%6;out.append(nexts[r]);nexts[r]+=9
 return out
def generate(tag,ids,control=False):
 ck('before_generate_'+tag);d=G/tag;d.mkdir();(d/'jobs.json').write_text(json.dumps(ids));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')]+(['control'] if control else []),check=True,env=env,timeout=START+9600-time.time())
 return [json.loads(x) for x in (d/'packets.jsonl').open()]
def sample(tag,ids,slow_ids=None):
 start=time.monotonic();bs=generate(tag,ids);rows=[];audits=[];nmap=0;slow=0
 for b in bs:
  ck('block_'+tag,trial=b['trial']);audits.append(sources.audit(b,BOOKS))
  for c in b['carriers']:
   physical.physical(c);r=M.row(b,c);rows.append(r);use_slow=slow_ids is None or b['trial'] in slow_ids;nmap+=verify.check(c,r,slow=use_slow);slow+=use_slow
 (G/tag/'rows.json').write_text(json.dumps(rows,sort_keys=True,allow_nan=False)+'\n');j,md=report.render(rows,required=len(ids));(G/tag/'tables.json').write_text(j);(G/tag/'report.md').write_text(md)
 receipt={'blocks':len(bs),'carriers':len(rows),'source_coordinate_audits':audits,'physical_characters':sum(sum(map(len,c['pt'])) for b in bs for c in b['carriers']),'literal_maps':nmap,'slow_discovery_packets':slow,'key_generation_attempts':[{'trial':b['trial'],'TC':b['carriers'][0]['key']['attempts'],'RA12':b['carriers'][0]['key']['core_attempts']} for b in bs],'source_cap':100000,'TC_cap_per_letter':10000,'RA12_cap_per_letter':100000,'outcome_replacements':0,'seconds':time.monotonic()-start}
 save(tag.upper()+'_AUDIT.json',receipt);ck('complete_'+tag,**{k:v for k,v in receipt.items() if k!='source_coordinate_audits'});return bs,rows,receipt

def controls():
 ck('before_controls');beg=time.monotonic();checks={}
 def check(name,observed,expected):
  checks[name]={'observed':observed,'expected':expected};assert observed==expected,(name,observed,expected)
 manifest=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/fine_inheritance_dose_forward_20261030/GENERATED_MANIFEST.json').read_text())['files'];src=G/'control_624.jsonl';check('624_packet_hash',hashlib.sha256(src.read_bytes()).hexdigest(),manifest['generated/main/packets.jsonl']['sha256']);check('624_packet_bytes',src.stat().st_size,manifest['generated/main/packets.jsonl']['bytes'])
 check('independent_graph_fixtures',verify.GD.run()['exact_closures'],[68,69,70])
 check('zero_e8',M.lag([[1,1],[1,1]])['E8'],None)
 for lag in (1,4,8,32,64):
  a=[0]+[1]*66;b=[0]+[2]*66;b[lag+1]=1;r=M.lag([a,b]);check('lag_'+str(lag),r['lag_counts'][lag-1],1)
  if lag==4:
   mutant=r['lag_counts'][1:]+[0];check('wrong_lag_witness',[r['lag_counts'][3],mutant[3]],[1,0])
 def edge(i,j,n,swap=False):
  return {'i':i,'j':j,'start':0,'end':n,'other_start':0,'other_end':n,'offset':0,'length':n,'arrows':[[a,(1-a if swap and a<2 else a)] for a in range(n)]}
 for n in (24,25,26):
  S=[list(range(n))]*3;H=[edge(0,1,n),edge(1,2,n),edge(0,2,n)];g,h=M.graph(S,H);check('triangle_'+str(n),[g['triangle_agreements'],g['triangle_failures'],h['triangle_agreements']],[n,0,n>=25])
 S=[list(range(25))]*3;g,h=M.graph(S,[edge(0,1,25),edge(1,2,25),edge(0,2,25,True)]);check('triangle_conflict',[g['triangle_agreements'],g['triangle_failures'],h['triangle_agreements']],[0,12,False])
 g,h=M.graph(S,[edge(0,1,25),edge(1,2,25),edge(0,2,25)],nodecap=0);check('UNKNOWN_closure',[g['closure_status'],h['closures']],['UNKNOWN',None])
 for n in (26,41,58,60,98):
  order=sources.mask_order(653900000,0,n);check('truncated_'+str(n),sorted(order),list(range(25,n)));prev=set()
  for q in M.DOSES:
   selected=set(order[:q*(n-25)//100]);assert prev<=selected;prev=selected
   check('donor_count_'+str((n,q)),len(selected),q*(n-25)//100)
   nat=list(range(n));ind=nat[:25]+[x+100 for x in nat[25:]];ind[25]=nat[25];mixed=[nat[j] if j in selected else ind[j] for j in range(n)]
   check('fixed_prefix_'+str((n,q)),mixed[:25],nat[:25]);check('coincident_'+str((n,q)),sum(mixed[j]==nat[j] for j in range(25,n)),len(selected)+int(25 not in selected))
 # q0/q1 against authenticated step569, preserving exact seed/key law.
 old=[json.loads(s) for s in (G/'control_569.jsonl').open()];tid=old[0]['trial'];b=generate('endpoint_controls_'+(sys.argv[2] if len(sys.argv)>2 else 'v1'),[tid],True)[0];audit=sources.audit(b,BOOKS);exp={r['arm']:r for r in old if r['trial']==tid}
 for q,arm in [(0,'INDEP'),(100,'NAT')]:
  c=next(c for c in b['carriers'] if c['dose']==q);check('569_'+arm,[c[k]==exp[arm][k] for k in ('pt','S','key')],[True]*3);physical.physical(c)
 for label,mutant in [('swapped',copy.deepcopy(b)),('mask',copy.deepcopy(b))]:
  if label=='swapped':mutant['nat'],mutant['indep']=mutant['indep'],mutant['nat']
  else:mutant['orders'][0][0],mutant['orders'][0][-1]=mutant['orders'][0][-1],mutant['orders'][0][0]
  try:sources.audit(mutant,BOOKS);caught=False
  except AssertionError:caught=True
  check(label+'_caught',caught,True)
 # Actual one-coordinate count mutant, at a noncoincident selected donor.
 mutant=copy.deepcopy(b);cc=next(c for c in mutant['carriers'] if c['dose']==90);i=0;order=mutant['orders'][i];j=next(j for j in order[:90*len(order)//100] if mutant['nat'][i][j]!=mutant['indep'][i][j]);before=cc['pt'][i][:];cc['pt'][i][j]=mutant['indep'][i][j]
 check('mask_count_numeric_witness',sum(x!=y for x,y in zip(before,cc['pt'][i])),1)
 try:sources.audit(mutant,BOOKS);caught=False
 except AssertionError:caught=True
 check('mask_count_mutant_caught',caught,True)
 # Real nine-body 624 low/high pair: independently establish all numeric floors.
 pair=None
 for line in (G/'control_624.jsonl').open():
  p=json.loads(line);cs={c['dose']:c for c in p['carriers'] if c['family']=='K0'};a,z=M.row(p,cs[90]),M.row(p,cs[100])
  if a['J5'] is False and z['J5'] is True:pair=(p,cs[90],cs[100],a,z);break
 assert pair is not None;p,low,high,a,z=pair;sources.audit(p,BOOKS,624)
 for c,r in [(low,a),(high,z)]:physical.physical(c);verify.check(c,r,slow=True)
 check('physical_nine_body_J_change',[a['J5'],z['J5']],[False,True]);checks['physical_nine_body_numeric_witness']={'trial':p['trial'],'low':a['graph'],'high':z['graph']}
 (G/'physical_instrument.json').write_text(json.dumps(pair,sort_keys=True))
 # Full64 consumer fixtures, all doses; serializing physical rows crosses real floors.
 patterns=[(0,1,1,1)]*8+[(0,0,1,1)]*8+[(0,0,0,1)]*8+[(1,0,0,0)]*4+[(1,1,0,0)]*4+[(1,1,1,0)]*4+[(0,0,0,0)]*28;fixtures=[]
 for i,pat in enumerate(patterns):
  for q,v in zip(M.DOSES,pat):
   r=copy.deepcopy(z if v else a);r.update(trial=653900100+i,language='en' if i%2==0 else 'fi',dose=q);fixtures.append(r)
 fixtures=json.loads(json.dumps(fixtures));rep_start=time.monotonic();j,md=report.render(fixtures);full=json.loads(j)
 check('full64_counts',[full['curves']['all'][str(q)]['J5']['pass'] for q in M.DOSES],[12,16,20,24])
 for key in ('90-95','95-98','98-100'):
  x=full['contrasts']['all'][key]['J5'];check('adjacent_shift_'+key,[len(x['gained_ids']),len(x['lost_ids']),x['mean_change']],[8,4,.0625])
 check('endpoint_shift',full['contrasts']['all']['90-100']['J5']['mean_change'],.1875)
 for rows,kwargs,want in [([],{},'MISSING_MAIN'),(fixtures[:-1],{},'MISSING_MAIN'),(fixtures,{'control':'FAIL'},'FAILED_CONTROL'),(fixtures,{'validation':'FAIL'},'FAILED_CONTROL'),(fixtures,{'runtime':'STOP'},'UNPOWERED_RUNTIME')]:
  jj,mm=report.render(rows,**kwargs);check('consumer_'+want+str(len(rows))+str(kwargs),json.loads(jj)['verdict'],want);assert want in mm
 unknown=copy.deepcopy(fixtures);unknown[0]['hits']['closures']=None;unknown[0]['J5']=unknown[0]['J6']=None
 jj,mm=report.render(unknown);check('consumer_UNKNOWN',len(json.loads(jj)['contrasts']['all']['90-95']['J5']['unknown_ids']),1)
 check('canonical_fixture_rebuild_sha256',hashlib.sha256(''.join(report.render(json.loads(json.dumps(fixtures)))).encode()).hexdigest(),hashlib.sha256((j+md).encode()).hexdigest())
 for c in b['carriers']:
  if c['dose']:
   r=M.row(b,c);verify.check(c,r,slow=True)
 report_seconds=time.monotonic()-rep_start
 save('CONTROLS.json',{'status':'PASS','checks':checks,'endpoint_audit':audit,'full_consumer_seconds':report_seconds,'seconds':time.monotonic()-beg,'alternate_coverage_and_literal_map_implemented_before_pilot':True})
 ck('controls_complete',seconds=time.monotonic()-beg)

def pilot():
 ck('before_pilot');assert json.loads((P/'CONTROLS.json').read_text())['status']=='PASS';bs,rows,r=sample('pilot',jobs(653000000,16))
 # A true seed regeneration into empty owned storage, all checks/report included.
 p2,r2,rp=sample('pilot_regeneration',jobs(653000000,2));by={b['trial']:b for b in bs};assert all(b==by[b['trial']] for b in p2)
 idx={(r['trial'],r['dose']):r for r in rows};assert all(r==idx[r['trial'],r['dose']] for r in r2)
 # Pilot includes slow discovery for every dose; conservative total main/validation/report projection.
 main_plus_validation=r['seconds']*8+rp['seconds']*4+2*json.loads((P/'CONTROLS.json').read_text())['full_consumer_seconds'];forecast=2*main_plus_validation+1200
 remaining_target=5400-(time.time()-START);remaining_hard=10800-(time.time()-START);passed=forecast<=remaining_target and forecast<=remaining_hard
 save('PILOT_GATE.json',{'status':'PASS' if passed else 'UNPOWERED_RUNTIME','excluded_blocks':16,'balanced':{'en':8,'fi':8},'full_pipeline_seconds':r['seconds'],'regeneration_2_seconds':rp['seconds'],'doubled_main_plus_validation_and_report_plus_delivery_reserve':forecast,'remaining_90min_target_seconds':remaining_target,'remaining_cap_seconds':remaining_hard,'release_rule':'controls and runtime only; no observed main-effect/corner forecast'})
 ck('pilot_complete',passed=passed,forecast_seconds=forecast)

def main():
 ck('before_main');assert json.loads((P/'PILOT_GATE.json').read_text())['status']=='PASS';ids=jobs(653100000,64);bs,rows,r=sample('main',ids,slow_ids=set(ids[:16]));(P/'ROWS.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');j,md=report.render(rows);(P/'TABLES.json').write_text(j);(G/'main/report.md').write_text(md);ck('main_complete',seconds=r['seconds'])
def rebuild():
 ck('before_validation');original=[json.loads(s) for s in (G/'main/packets.jsonl').open()];ids=[b['trial'] for b in original[:8]];bs,rows,r=sample('regeneration',ids);idx={b['trial']:b for b in original};assert all(b==idx[b['trial']] for b in bs)
 allrows=json.loads((P/'ROWS.json').read_text());by={(r['trial'],r['dose']):r for r in allrows};assert all(r==by[r['trial'],r['dose']] for r in rows)
 # Recount every raw array independently again; subset discovery was separate in main.
 maps=0
 for b in original:
  sources.audit(b,BOOKS)
  for c in b['carriers']:maps+=verify.check(c,by[b['trial'],c['dose']])
 j,md=report.render(json.loads((P/'ROWS.json').read_text()));assert j==(P/'TABLES.json').read_text() and md==(G/'main/report.md').read_text();(P.parent.parent/'notes/K0_NEAR_FULL_INHERITANCE_DOSE_20261030.md').write_text(md)
 save('VALIDATION.json',{'status':'PASS','all_source_coordinates':64*1027,'all_physical_original_packets':256,'all_physical_characters':256*1027,'independent_raw_recounts':256,'slow_discovery_distinct_main_blocks':16,'slow_discovery_balanced':{'en':8,'fi':8},'slow_discovery_packets':64,'regenerated_blocks':8,'regenerated_packets':32,'regenerated_balanced':{'en':4,'fi':4},'seed_to_mask_source_map_row_packet_equal':True,'canonical_tables_bootstrap_and_markdown_equal':True,'literal_maps_recounted':maps,'seconds_regeneration':r['seconds']})
 ck('validation_complete')
if __name__=='__main__':
 command=sys.argv[1]
 try:globals()[command]()
 except Exception as e:
  with (P/'ATTEMPTS.jsonl').open('a') as f:f.write(json.dumps({'command':command,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exception':repr(e),'traceback':traceback.format_exc()})+'\n')
  raise
