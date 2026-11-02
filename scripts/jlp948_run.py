"""Step948 synthetic pilot and conditional ladder; calls priced before launch."""
from jlp948_engine import *
from jlp948_stage_g import run as stageg
from jlp948_finalize import finalize_domains
import jlp948_source as SRC
SRC.BOOKIDS=[2161,2162,2163,2163]
STAGE34_MAX=6600

def prepare():
 clock('stage3_prepare_before');assert read(D/'LPROP_SOUNDNESS.json')['label']=='LPROP_SOUND'
 old=read(ROOT/'results/arc_tied_actions_20261102/PINS.json');paths=[ROOT/x['path'] if not Path(x['path']).is_absolute()else Path(x['path'])for x in old['files'] if '/scripts/'in x['path']or '/joint_pairs_20261102/'in x['path']or '/crib_rung_20261102/'in x['path']or '/arc_solver_ladder_20261102/'in x['path']]
 pins=[]
 for p in paths:
  if p.is_file():pins.append(pin(p))
 assert pin(ROOT/'results/joint_pairs_20261102/joint920.cpp')['sha256']=='d9be0ab888b67a4d7801cdff73b13859d025ac20231733a4ebeaab46856ba33f'
 write(D/'PINS.json',dict(files=pins,owned_core=pin(ROOT/'scripts/jlp948_native.cpp'),historical_935_pins=pin(ROOT/'results/arc_tied_actions_20261102/PINS.json')))
 excluded=set(read(ROOT/'results/joint_passages_v2_20261102/EXCLUSIONS.json')['book_ids'])
 excluded.update(read(ROOT/'results/joint_passages_v2_20261102/SOURCE_DISJOINTNESS.json')['new_exclusion_ids'])
 excluded.update([1232,1250,2814,408,730,36,160,514,35])
 old62=read(ROOT/'results/marathon62_20261102/SOURCES.json');excluded.update(old62['excludes_934_943']);excluded.update(x['book']for x in old62['rows']);excluded.update([1023,1024,1025,1026])
 assert not excluded.intersection(SRC.BOOKIDS)
 protocol=dict(books=SRC.BOOKIDS[:3],excluded_ids=sorted(excluded),source='Unchanged924 three-context copied-field word-aligned prose;all18passage/36forkchecks before solve',seeds=[948300000,948300001,948370000],key_seed_offset=100000,anchor='Two plants with full actions and readers/origin supplied,all83labels unknown,no crib;600seconds per call,each with and without LPROP. One matched924 different-prose/random-action kernel null under donor0 supply,600seconds withLPROP. All5outputs sealed before grading. Null is inside fully-unknown legal model; its negative role is conditional on donor actions/readers,not a general null exclusion.',stop='If LPROP does not solve both plants,LABELS_STILL_WALL;skipladder;atmost20machine-minute single diagnostic at f=.75labels,fullysuppliedactions/readers and rootdomaincurve.',ladder='IfanchorbothSAT:actions-only then f=.60,.40,.20,0labels,actionsfree,thenfullyunknown;300/1200/3600seconds as budgets permit;bothplantsandnull each reachedrung;escalate only previouslysolvedrungs. Forecastonly>=3solvedpoints/plant;upper<=10hrequired forjointpackage.',stage34_machine_seconds=6600,before_generation=True)
 write(D/'ANCHOR_PROTOCOL.json',protocol)
 books=[];tic=time.monotonic()
 for bid in SRC.BOOKIDS[:3]:
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';raw=urllib.request.urlopen(url,timeout=40).read();(G/'books'/f'pg{bid}.txt').write_bytes(raw)
  t=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',t);b=re.search(r'\*\*\* END OF .*?\*\*\*',t);assert a and b;t=re.sub('[^a-z]+',' ',t[a.end():b.start()].lower()).strip();(G/'books'/f'text{bid}.txt').write_text(t)
  books.append(dict(book=bid,url=url,raw=pin(G/'books'/f'pg{bid}.txt'),normalized=pin(G/'books'/f'text{bid}.txt')))
 charge('stage3_public_source',time.monotonic()-tic);write(D/'BOOKS.json',dict(rows=books,excluded_ids=sorted(excluded),excluded_unfinished944_outputs_by_owner_rule=True))
 jobs=[]
 for i,seed in enumerate(protocol['seeds']):
  name=['plant0','plant1','null'][i];p,t=SRC.packet(name,i,seed);p['crib']=[[-1]*n for n in L];p['class_digest']=digest(input_plan(p));write(G/'inputs'/f'{name}.json',p);write(G/'answers'/f'{name}.json',t);jobs.append(dict(id=name,input=pin(G/'inputs'/f'{name}.json'),answer=pin(G/'answers'/f'{name}.json'),framing=check(p['cipher'])))
 write(D/'INPUTS.json',dict(rows=jobs));write(D/'ANCHOR_FREEZE.json',dict(protocol=pin(D/'ANCHOR_PROTOCOL.json'),inputs=pin(D/'INPUTS.json'),files=[pin(p)for p in sorted((ROOT/'scripts').glob('jlp948_*'))],binary=pin(BINARY),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('stage3_prepare_complete');stageg('stage3_prepare')

def stage34used():
 return sum(json.loads(x)['seconds']for x in (D/'MACHINE.jsonl').read_text().splitlines()if json.loads(x)['stage'].startswith(('anchor_','diagnostic_','ladder_')))
def runone(p,k,tag,cap,enabled=True,labels=0):
 clock('before_'+tag,priced_seconds=cap,stage34_remaining=STAGE34_MAX-stage34used());assert stage34used()+cap+2<=STAGE34_MAX
 fixed=dict(D_partial={},read_partial={str(j):v for j,v in enumerate(k['read'])},actions_partial={str(j):maps(k)[j*83:(j+1)*83]for j in range(27)})
 if labels:
  order=list(range(83));random.Random(948400000).shuffle(order);fixed['D_partial']={str(j):k['D'][j]for j in order[:int(83*labels)]}
 p=copy.deepcopy(p);p['fixed']=fixed
 if enabled:os.environ.pop('JLP948_DISABLE',None)
 else:os.environ['JLP948_DISABLE']='1'
 ip=G/'inputs'/f'{tag}.json';op=G/'outputs'/f'{tag}.json';assert not op.exists(),'one frozen call only';write(ip,p);tic=time.monotonic()
 z=core(p,k['read'],fixed,cap,tag,-1);elapsed=time.monotonic()-tic;charge(tag,elapsed);z.update(id=tag,input=pin(ip),lprop=enabled,label_fraction=labels);write(op,z)
 def sizes(name):return [len(x)for x in z.get(name,[])]
 row=dict(id=tag,status=z['status'],seconds=elapsed,nodes=z.get('nodes'),domain_sizes_before=sizes('root_domains_before'),domain_sizes_after=sizes('root_domains_after'),before_total=sum(sizes('root_domains_before')),after_total=sum(sizes('root_domains_after')),path_cuts=z.get('label_path_cuts'),hall_cuts=z.get('hall_cuts'),output=pin(op));clock('after_'+tag,status=z['status'],seconds=elapsed,before=row['before_total'],after=row['after_total']);return row

def grade(row,truth):
 z=read(row['output']['path'])
 if z['status']!='SAT':return dict(complete=False,correct=None,readable=False)
 p=read(z['input']['path']);verify(p,z['key'],z['plaintext']);target=truth['source']['pt'];diff=[[b,t,a,v]for b,(x,y)in enumerate(zip(target,z['plaintext']))for t,(a,v)in enumerate(zip(x,y))if a!=v]
 return dict(complete=True,correct=1027-len(diff),residuals=diff,physical_reencryption=True,equivalence_certified=True)
def anchor():
 clock('stage3_before');stageg('stage3_before');rows=[];jobs=read(D/'INPUTS.json')['rows'];ks=[read(j['answer']['path'])['key']for j in jobs]
 for i in range(2):
  p=read(jobs[i]['input']['path'])
  for enabled in [False,True]:
   tag=f'anchor_plant{i}_'+('lprop'if enabled else'baseline');r=runone(p,ks[i],tag,600,enabled);rows.append(r);write(D/'ANCHOR_CHECKPOINT.json',dict(rows=rows,graded=False))
 p=read(jobs[2]['input']['path']);rows.append(runone(p,ks[0],'anchor_null_lprop',600,True))
 write(D/'ANCHOR_SEAL.json',dict(outputs=[r['output']for r in rows],before_grading=True))
 for r in rows:r['grade']=grade(r,read(jobs[2 if 'null'in r['id']else int(r['id'][12])]['answer']['path']))
 good=sum(r['status']=='SAT'for r in rows if '_lprop'in r['id']and 'plant'in r['id'])
 label='ANCHOR_SOLVES'if good==2 else'LABELS_STILL_WALL';write(D/'ANCHOR.json',dict(label=label,rows=rows));clock('stage3_complete',label=label);stageg('stage3_complete')
 if good<2:diagnostic(jobs,ks)
 else:raise RuntimeError('ANCHOR_SOLVED_CONTINUE_LADDER_IMPLEMENTATION')

def diagnostic(jobs,ks):
 clock('diagnostic_before');rows=[]
 for i in range(2):rows.append(runone(read(jobs[i]['input']['path']),ks[i],f'diagnostic_plant{i}_f075',590,True,.75))
 write(D/'DIAGNOSTIC_SEAL.json',dict(outputs=[r['output']for r in rows],before_grading=True))
 for i,r in enumerate(rows):r['grade']=grade(r,read(jobs[i]['answer']['path']))
 write(D/'DIAGNOSTIC.json',dict(rows=rows,label='NO_SLOPE',curve_fractions=[0,.75],only_one_diagnostic=True));write(D/'FORECAST.json',dict(label='NO_SLOPE',step_label='LABELS_STILL_WALL',fully_unknown_upper_hours=None,reason='Anchor did not solve both plants; ladder prohibited. Fewer than three solved points per plant; UNKNOWN caps are not solve-time samples.',ladder_points=[],joint_gate_and_request_created=False));clock('diagnostic_complete');stageg('stage4_skipped')
if __name__=='__main__':globals()[sys.argv[1]]()
