print('STAGES763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common763 import *
def baseline():return dict(controls_done=True,items={},repairs=load(P/'REPAIRS.json'),complete=True,built=True,powered=True,s2_lost=False,floors_lost=False,short_run=True,short_power=True)
def quickstats(b,k,r,n):return dict(groups={'K0_BRANCH_NULL/all':{'events':{'CM':D.event(n)}}},comparisons={a+'/all':{'CM':D.paired(b[:len(v)],v)}for a,v in [('K0',k),('R_6_3',r),('K0_BRANCH_NULL',n)]})
def density_validate(train,held,probs,lr):
 assert not({r['source_hash']for r in train}&{r['source_hash']for r in held}),'training rows in heldout'
 for i,v in enumerate(lr):assert math.isclose(v,math.log2(probs['K0'][i]/probs['K0_BRANCH'][i])),'LR inverted'
def density_fit(rows):
 out={}
 for lang in ('all','en','fi'):
  rr=[r for r in rows if r['id']in ('K0','K0_BRANCH')and(lang=='all'or r['language']==lang)]
  train=[r for r in rr if int(digest(['split763',r['source_hash']]),16)%2==0];held=[r for r in rr if int(digest(['split763',r['source_hash']]),16)%2==1];assert train and held
  vals=sorted(r['T_short']for r in train);bounds=sorted({vals[min(len(vals)-1,math.ceil(j*len(vals)/10)-1)]+.5 for j in range(1,10)})
  counts={a:[0]*(len(bounds)+1)for a in ('K0','K0_BRANCH')}
  for r in held:counts[r['id']][int(np.searchsorted(bounds,r['T_short'],side='right'))]+=1
  probs={a:((np.array(v)+.5)/(sum(v)+.5*len(v))).tolist()for a,v in counts.items()};lr=np.log2(np.array(probs['K0'])/np.array(probs['K0_BRANCH'])).tolist();density_validate(train,held,probs,lr)
  power={a:sum(c*abs(x)for c,x in zip(v,lr))/sum(v)for a,v in counts.items()}
  out[lang]=dict(bounds=bounds,counts=counts,probabilities=probs,log2_LR=lr,power_bits=power,train_hash=digest(sorted((r['source_hash'],r['id'])for r in train)),held_hash=digest(sorted((r['source_hash'],r['id'])for r in held)),train_n=len(train),held_n=len(held))
 return out

def iid(seed):
 rng=random.Random(seed);seq=[[]for _ in L]
 for c in range(max(L)):
  used={}
  for group in B.V.node_groups(c):
   g=[i for i in group if c<L[i]]
   if not g:continue
   rep=min(g);parent=min(j for j in range(9)if j==rep or c-1<B.fork(rep,j));forbid={seq[i][-1]for i in g if c}|used.get(parent,set());x=rng.choice([a for a in range(83)if a not in forbid])
   for i in g:seq[i].append(x)
   used.setdefault(parent,set()).add(x)
 return seq

def start():
 clock('stage0_start');save('START.json',dict(utc=START.isoformat(),end_utc=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),awake_cap_seconds=14400,reserve_seconds=RESERVE,workers=1,threads=1,namespace=763000000,raw_eye_open_attempts=0))
 save('REPAIRS.json',dict(pre_no_value=[dict(event='canceled_stalled_apply_patch',UTC='2026-10-31T06:13:04Z',values_emitted=False)],post_no_value=[],logic=[],formatting=[],bookkeeping=[]))
 pp=[ROOT/'results/map_corner_redteam_20261031'/f for f in ('source759.py','run759.py','stages759.py','decision759.py','core759.cpp','keys759.cjs','validate759.py')]+[ROOT/'results/branch_return_20261031'/f for f in ('machine761.cjs','common761.py')]+[ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/flat_arm_redteam_20261030/core751.cpp',ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/eye_map_source_20261030/INPUT.json']
 save('INPUT_PINS.json',[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in pp])
 for src,out in [(ROOT/'results/map_corner_redteam_20261031/core759.cpp',G/'core759.dylib'),(ROOT/'results/flat_arm_redteam_20261030/core751.cpp',G/'core751.dylib'),(P/'extra763.cpp',G/'extra763.dylib')]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(out)],check=True,env=os.environ.copy())
 native();eye=rank(sites=B.SITES);slow=slow_rank(sites=B.SITES);assert all(eye[k]==v for k,v in slow.items());save('EYE_RECOUNT.json',dict(**eye,rank_E8_exact=[sum(eye['rank_bins'][:2]),sum(eye['rank_bins'][:4])],source='committed SITES only; no raw Eye read'))
 e=[dict(c=40,lag=16,bin=2,i=i,j=j)for i,j in itertools.combinations((0,1,2),2)];assert sum(rank_edges(e))==2 and len(e)==3
 checks=[]
 for t in range(128):
  seq=iid(763010000+t);ev=B.events(seq);a=rank_edges(ev);assert a==rank_edges(ev,tie_order=1);slow=slow_rank(seq);fast=rank(seq);assert all(fast[k]==v for k,v in slow.items());checks.append(digest(fast))
 save('RANK_CONTROLS.json',dict(status='PASS',three_way=dict(node_events=3,rank_events=2),random_order_checks=128,hash=digest(checks),proof='For each clock and bin b, accepted edges equal graphic rank(E through b)-graphic rank(E before b). All lags in each bin are consecutive in ascending order. Connected components fix rank, hence tie order cannot change bin counts. This also proves the block graph case.'))
 with Keys()as keys:
  receipts=[];fixtures=[]
  for i in range(8):
   s=S.generate(763020000+i,i,2);kk=keys.call(s['A'],s['trial']);q=packet(s,kk['K0_BRANCH'],'K0_BRANCH','pre');assert q['key']['spare']==next(p for p in range(83)if p not in q['key']['read']);physical(q)
   assert not any(x==y for b in q['S']for x,y in zip(b,b[1:]))
   for a,b,f in S.TREE:assert q['S'][a][:f]==q['S'][b][:f]
   k0=packet(s,kk['K0'],'K0','pre');assert kk['K0_BRANCH']['tables'][0]==kk['K0']['actions']
   assert all(q['S'][j][:3]==k0['S'][j][:3]for j in range(9))and all(q['S'][j][:6]==k0['S'][j][:6]for j in (3,4,5,6,7,8))
   assert all(q['S'][j][3:]!=k0['S'][j][3:]for j in (0,1,2))and all(q['S'][j][6:]!=k0['S'][j][6:]for j in (3,4,5,6,7,8))
   for tab in q['key']['tables']:
    for a,u in enumerate(tab):assert sorted(u)==list(range(83))and all(u[x]!=q['key']['read'][a]for x in q['key']['read'])
   fixtures.append((s,kk));receipts.append(dict(trial=s['trial'],language=s['language'],source_hash=digest(s),key_hash=digest(kk),cipher_hash=digest(q['S'])))
  s,kk=fixtures[0];pt=[b[:]for b in s['pt']];word=[0,1,2,3,4,5,0,1,2,6,7,8,3,4,9,10,0,1];pt[0][50:68]=word;pt[3][60:78]=word;s=dict(s,pt=pt,source_hash=digest(pt));a=packet(s,kk['K0'],'K0','fixture');b=packet(s,kk['K0_BRANCH'],'K0_BRANCH','fixture');found=lambda q:any(h['i']==0 and h['j']==3 and h['other_start']-h['start']==10 and h['start']<=50 and h['start']+h['length']>=68 for h in short(q['S']))
  assert found(a)and not found(b);assert canon(short(a['S']))==canon(short_slow(a['S']));save('SHORT_FIXTURE.json',dict(status='PASS',unequal_clock=10,shared_text_length=18,K0_found=True,K0_BRANCH_found=False))
  base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/map_corner_redteam_20261031/generated/main');old=[]
  for q in stream(base/'packets.jsonl'):
   if q['id']=='K0_w2'and not q['control']:old.append(q)
   if len(old)==8:break
  oldsrc={(s['trial'],s['w']):s for s in stream(base/'sources.jsonl')if s['trial']in {q['trial']for q in old}and s['w']==2};replays=[]
  for q in old:
   ss=S.generate(q['trial'],q['index'],2);assert canon(ss)==canon(oldsrc[ss['trial'],2]);kk=keys.call(ss['A'],ss['trial']);new=W.packet(ss,kk['K0'],'K0_w2','main');assert canon(q)==canon(new);replays.append(dict(trial=q['trial'],source_hash=digest(ss),packet_hash=digest(new)))
 save('CODEC_SOURCE_CONTROLS.json',dict(status='PASS',new8=receipts,saved759_replays=replays,route='Each source uses pt[0][2] for table1; pt[3][5],pt[5][5],pt[4][5] name tables2,3,4. Fork constraints make them distinct. Decoder routes after emission using only its just-decoded letter, before update; no identity/future read/reset.'))
 cc=[[],[]]
 for group in (0,1):
  for t in range(512):
   seq=iid(763030000+group*10000+t);v=rank(seq);cc[group].append([v['Xc'],v['Zc'],len(short(seq))])
 arr=[np.array(v,float)for v in cc];z=(arr[0].mean(0)-arr[1].mean(0))/np.sqrt(arr[0].var(0,ddof=1)/512+arr[1].var(0,ddof=1)/512);assert np.all(abs(z)<5)
 save('IID_CONTROL.json',dict(status='PASS',n_each=512,fields=['Xc','Zc','T_short'],observed_mean=arr[0].mean(0).tolist(),independent_expected_mean=arr[1].mean(0).tolist(),z=z.tolist(),stated_z_limit=5,conditioning='uniform83 on tree; distinct fork siblings,no doubles; disjoint Monte Carlo expected values, not analytic expectations'))
 controls_and_power()
 save('PROTOCOL.json',dict(frozen=True,CM='759 unchanged',map_labels=MAPLABELS,short_labels=SHORTLABELS,primary=load(P/'POWER.json')['allocation'],pilot_n=256,pilot_null=64,main_null_fraction=.5,report_n=512,source='759 unchanged source/generator/32sweeps/book rotation; namespace763000000+',T_short='frozen751 maximal isomorph detector,min16,repeat_constraints2,literal_fraction<=.25,same offset,retain16..23,contained>=24 excluded;12..15 report only',split='sha256 canonical [split763,source_hash] modulo2',bins='train pooled integer quantiles .1..9,ties together,at most10;heldout counts,add.5 smoothing',power='each arm expected absolute log2LR>=1 under ALL,EN,FI;Eye only after immutable seal',short_threshold_bits=3,posthoc=['blocks','rank','Xc','clocks2/5','w2','16-23','8x'],exposed=['sites','map','raw/event bins','S2','share1.0','J(L)22..26']))
 save('STAGE0_CHECKPOINT.json',dict(status='PASS',clock=clock('stage0_complete'),Eye_read=0))
def controls_and_power():
 st=baseline();seal_state(st);n=128;fx=G/'fixtures';fx.mkdir(exist_ok=True);receipts=[]
 def cohort(nb=20,nk=0,nr=20,nn=0):
  rows=[]
  for t in range(n):
   for arm,pos in [('K0_BRANCH',t<nb),('K0',t>=n-nk),('R_6_3',t>=n-nr),('K0_BRANCH_NULL',t>=n-nn)]:
    rr=W.fixture_row(t,'K0_w2',pos);rr.update(id=arm,trial=t,stage='fixture',control=arm.endswith('_NULL'),source_hash='fixture'+str(t),index=t,book=0,rank_bins=[4,6,10,15,17],rank_E8=10/35,Xc=11,Zc=7,T_short=0,b=110,share=1,rank_event_ratio=.8,C5=True);rr['packet_hash']=digest([t,arm,pos]);rows.append(rr)
  for rr in rows:
   if rr['control']:rr['parent_hash']=next(x['packet_hash']for x in rows if x['id']=='K0_BRANCH'and x['trial']==rr['trial'])
  return rows
 cases=[('FAILED_CONTROL',dict(controls_done=False),{}),('INCOMPLETE',dict(complete=False),{}),('NOT_BUILT',dict(built=False),{}),('UNPOWERED',dict(powered=False),{}),('BRANCH_S2_LOST',dict(s2_lost=True),{}),('BRANCH_FLOORS_LOST',dict(floors_lost=True),{}),('BRANCH_NULL_REACHES',{},dict(nn=20)),('BRANCH_LEADS',{},{}),('BRANCH_LIFTS',{},dict(nr=60)),('BRANCH_NO_GAIN',{},dict(nb=0)),('BRANCH_UNRESOLVED',{},dict(nb=20))]
 for label,change,counts in cases:
  rr=cohort(**counts)
  if label=='BRANCH_UNRESOLVED':rr=[r for r in rr if not r['control']or r['trial']>=64]
  path=fx/(label+'.json');save(path.name,rr,fx);zz=tables(load(path));ss=baseline();ss.update(change);seal_state(ss);actual=finalizer(zz,dict(log2_LR=0));assert actual['map_label']==label,(label,actual);assert renderer(actual).startswith(label+';');receipts.append(dict(label=label,row_hash=sha(path),actual=actual))
 zz=tables(cohort())
 for label in SHORTLABELS:
  ss=baseline();ss.update(controls_done=label!='FAILED_CONTROL',short_run=label!='NOT_RUN',short_power=label!='SHORT_WEAK');seal_state(ss);v=3 if label=='SHORT_ONE_TABLE'else -3 if label=='SHORT_BRANCHED'else 0;actual=finalizer(zz,dict(log2_LR=v));assert actual['short_label']==label;receipts.append(dict(label=label,actual=actual))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order=['K0_BRANCH','K0','R_6_3','K0_BRANCH_NULL'],fixtures=receipts))
 faults=[];ee=[dict(c=30,lag=2,bin=0,i=0,j=1),dict(c=30,lag=6,bin=1,i=1,j=2),dict(c=30,lag=10,bin=2,i=0,j=2)]
 assert rank_edges(ee)!=rank_edges(ee,descending=True);faults.append('descending_Kruskal');assert sum(rank_edges(ee))!=len(ee);faults.append('sibling_double_count')
 rr=cohort();bad=json.loads(canon(rr));next(r for r in bad if r['control'])['parent_hash']='wrong'
 try:tables(bad)
 except AssertionError:faults.append('unmatched_null')
 else:raise AssertionError('null mutant survived')
 bad=json.loads(canon(rr));next(r for r in bad if r['id']=='K0')['source_hash']='wrong'
 try:tables(bad)
 except AssertionError:faults.append('wrong_trial')
 else:raise AssertionError('pair mutant survived')
 with Keys()as keys:
  s=S.generate(763050000,0,2);kk=keys.call(s['A'],s['trial']);q=packet(s,kk['K0_BRANCH'],'K0_BRANCH','fixture');k=q['key']
  def wrong(pt,body,kind):
   deck=k['deck'][:];out=[];last=None;rt=0
   for c,a in enumerate(pt):
    faces=[deck[p]for p in k['read']]
    if last in faces:faces[faces.index(last)]=deck[k['spare']]
    out.append(faces[a]);last=faces[a]
    if kind=='body':rt=[1,1,1,2,4,3,4,4,4][body]
    else:
     clock1,clock2=(3,6)if kind=='clock'else(2,5);aa=pt[min(c+1,len(pt)-1)]if kind=='future'else a
     if c==clock1 and aa==k['routing']['first']:rt=1
     if c==clock2 and rt!=1:rt=k['routing']['second'].get(str(aa),2)
    deck=[deck[p]for p in k['tables'][rt][a]]
   return out
  for kind in ('clock','future','body'):assert any(wrong(pt,i,kind)!=q['S'][i]for i,pt in enumerate(q['pt']));faults.append('wrong_route_'+kind)
 seq=iid(763050001);seq[3][50:78]=[(x+1)%83 for x in seq[0][40:68]];hh=passages(seq);assert any(h['i']==0 and h['j']==3 and h['length']>=24 for h in hh);assert all(h['length']<24 for h in short(seq));faults.append('long_as_short')
 probs={'K0':[.75,.25],'K0_BRANCH':[.25,.75]};lr=[math.log2(3),-math.log2(3)];tr=[dict(source_hash='train')];he=[dict(source_hash='held')]
 for name,tx,hx,lx in [('training_rows_in_heldout',tr,tr,lr),('LR_inverted',tr,he,[-v for v in lr])]:
  try:density_validate(tx,hx,probs,lx)
  except AssertionError:faults.append(name)
  else:raise AssertionError(name+' survived')
 try:assert (P/'SHORT_SEAL.json').exists(),'Eye before seal'
 except AssertionError:faults.append('Eye_before_seal')
 else:raise AssertionError('unsealed Eye allowed')
 save('FAULTY_CONSUMERS.json',dict(status='PASS',caught=faults))
 seal_state(baseline());rng=np.random.default_rng(763060000);powers=[];allocation=2048
 # Cache exact tails and CP bounds; computations unchanged.
 from functools import lru_cache
 D.tail=lru_cache(None)(D.tail);D.interval=lru_cache(None)(D.interval)
 for nn in (2048,4096):
  results=[]
  for rates in ((.001,.01,.015),(.001,.001,.015)):
   labels=collections.Counter()
   for rep in range(1000):
    k,b,r=[(rng.random(nn)<p).tolist()for p in rates];nul=(rng.random(nn//2)<.001).tolist();payload=json.loads(canon(dict(branch=b,K0=k,R=r,null=nul)));zz=quickstats(payload['branch'],payload['K0'],payload['R'],payload['null']);lab=finalizer(zz,dict(log2_LR=0))['map_label'];labels[lab]+=1
   success=sum(labels[x]for x in ('BRANCH_LIFTS','BRANCH_LEADS'))if rates[1]==.01 else labels['BRANCH_NO_GAIN'];results.append(dict(rates=list(rates),labels=dict(labels),power=success/1000,exact95=D.interval(success,1000)))
  powers.append(dict(n=nn,null_n=nn//2,results=results));allocation=nn
  if all(r['power']>=.7 for r in results):break
 powered=all(r['power']>=.7 for r in powers[-1]['results']);st=baseline();st['powered']=powered;st['complete']=not powered
 items={name:dict(classification=cl,status='DONE',receipt=re)for name,cl,re in [('rank_Xc_Zc','VERDICT','RANK_CONTROLS.json'),('T_short','VERDICT','SHORT_FIXTURE.json'),('source_closure_hard_check','VERDICT','CODEC_SOURCE_CONTROLS.json'),('branch_encoder_independent_decoder','VERDICT','CODEC_SOURCE_CONTROLS.json'),('CM_floors_raw_bins_graph_null','VERDICT','FINALIZER_REHEARSAL.json'),('reducers_exact_intervals_join','VERDICT','FINALIZER_REHEARSAL.json'),('train_density_LR_power_gates','VERDICT','FAULTY_CONSUMERS.json'),('label_branches_finalizer_renderer_validator','VERDICT','FINALIZER_REHEARSAL.json'),('whole_rule_power','VERDICT','POWER.json'),('saved_recount_b_share_transfer_recall','DESCRIPTIVE','RANK_CONTROLS.json'),('source_key_object_regeneration','VERDICT','CODEC_SOURCE_CONTROLS.json'),('iid','DESCRIPTIVE','IID_CONTROL.json')]}
 st['items']=items;seal_state(st);save('CONTROL_CHECKLIST.json',dict(status='DONE',before_first_cohort=True,items=items));save('POWER.json',dict(status='PASS'if powered else'UNPOWERED',allocation=allocation,cohorts=powers,repetitions=1000,coupling='independent; exact paired tests through real sealed-state finalizer;ownnull.001',row_order=['branch','K0','R','null']))
 save('PRE_COHORT_SEAL.json',dict(clock=clock('controls_ready'),checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),code={f:sha(P/f)for f in ('common763.py','stages763.py','extra763.cpp','keys763.cjs')},ledger_hash=sha(P/'CONTROL_LEDGER.json')))
def placement(values,x):
 n=len(values);lo=sum(v<x for v in values);hi=sum(v<=x for v in values);return dict(value=x,midrank=(lo+hi)/(2*n),envelope=[D.interval(lo,n)[0],D.interval(hi,n)[1]])
def recount():
 clock('stage1_start');native();eye=rank(sites=B.SITES);out={};missing=[]
 paths=[('751',ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'),('761',ROOT/'results/branch_return_20261031/generated/fresh/packets.jsonl'),('752',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/map_corner_confirm_20261031/generated/main/packets.jsonl')),('759',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/map_corner_redteam_20261031/generated/main/packets.jsonl'))]
 for name,path in paths:
  if not path.exists():missing.append(str(path));continue
  cols=collections.defaultdict(list)
  for q in stream(path):
   if q.get('control')or(name=='751'and q['id']not in ('K0','K0_LOW','R_6_3')):continue
   arm=q.get('arm',q.get('id'));r=rank(q['S']);raw=R.returns(q['S']);r.update(raw_bins=raw['bins'],raw_E8=raw['E8'],b=bvalue(q['S']),share=share(q['S']),raw_X=sum(len(e['aliases'])for e in B.events(q['S'])if e['cross']and e['lag']<=32),X=sum(e['cross']and e['lag']<=32 for e in B.events(q['S'])));cols[arm].append(r)
  for arm,rr in cols.items():
   def summary(v,x):return dict(**D.describe(v),Eye=placement(v,x))
   eraw=[4,11,17,34,17]
   out[name+'/'+arm]=dict(n=len(rr),raw_bins=[summary([r['raw_bins'][k]for r in rr],eraw[k])for k in range(5)],event_bins=[summary([r['event_bins'][k]for r in rr],eye['event_bins'][k])for k in range(5)],rank_bins=[summary([r['rank_bins'][k]for r in rr],eye['rank_bins'][k])for k in range(5)],raw_E8=summary([r['raw_E8']for r in rr if r['raw_E8']is not None],15/66),rank_E8=summary([r['rank_E8']for r in rr if r['rank_E8']is not None],eye['rank_E8']),Xc=summary([r['Xc']for r in rr],11),Zc=summary([r['Zc']for r in rr],7),rank_event_ratio=D.describe([sum(r['rank_bins'])/sum(r['event_bins'])for r in rr if sum(r['event_bins'])]),share_at_or_below_Eye_1=sum(r['share']<=1 for r in rr if r['share']is not None)/len(rr))
   if name=='761':
    vals=sorted(r['Xc']for r in rr);out[name+'/'+arm]['Xc_table']=dict(median=statistics.median(vals),q975=float(np.quantile(vals,.975,method='inverted_cdf')),q995=float(np.quantile(vals,.995,method='inverted_cdf')),midrank=placement(vals,11)['midrank'])
    if arm=='K0':
     sel=[r for r in rr if r['X']>=18];tight=[r for r in rr if r['b']<=126];out[name+'/'+arm]['X18']=dict(n=len(sel),median_b=statistics.median(r['b']for r in sel)if sel else None,tight_n=len(tight),tight_X18=sum(r['X']>=18 for r in tight))
   if name=='751':
    first=rr[:300];out[name+'/'+arm]['first300']=dict(rank_bins=[statistics.median(r['rank_bins'][k]for r in first)for k in range(5)],rank_E8=statistics.median(r['rank_E8']for r in first),rank_event_share=D.describe([sum(r['rank_bins'])/sum(r['event_bins'])for r in first]))
  clock('stage1_'+name+'_checkpoint',packets=sum(map(len,cols.values())))
 save('SAVED_RECOUNT.json',dict(status='REPORT_ONLY',cells=out,missing=missing,Eye=eye,raw_Eye_bins=[4,11,17,34,17]));save('STAGE1_CHECKPOINT.json',clock('stage1_complete',cells=len(out)))

def ownnull(q):
 old=W.codec
 def codec(k,seq,physical=False):return branch_codec(k,seq,physical)if 'tables'in k else old(k,seq,physical)
 W.codec=codec
 try:return W.null_packet(q)
 finally:W.codec=old

def run_cohort(stage,n,base,null_n,report_n=0):
 clock(stage+'_start',n=n,null_n=null_n,report_n=report_n);native();folder=G/stage;folder.mkdir(exist_ok=True);tim=collections.defaultdict(float);counts=collections.Counter();rs=[];t0=time.monotonic()
 with Keys()as keys,(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  for i in range(n):
   trial=base+i;t=time.monotonic();s=S.generate(trial,i,2);tim['source']+=time.monotonic()-t;sf.write(canon(s)+'\n');t=time.monotonic();kk=keys.call(s['A'],trial);tim['keys']+=time.monotonic()-t
   specs=[('K0',s,kk['K0']),('K0_BRANCH',s,kk['K0_BRANCH']),('R_6_3',s,kk['R_6_3'])]
   if i<report_n:
    for w in (1,3):
     sw=S.generate(trial,i,w);sf.write(canon(sw)+'\n');specs.append(('K0_BRANCH_w'+str(w),sw,kk['K0_BRANCH']))
   for arm,src,key in specs:
    t=time.monotonic();q=packet(src,key,arm,stage);tim['codec']+=time.monotonic()-t;t=time.monotonic();physical(q);tim['physical']+=time.monotonic()-t;t=time.monotonic();r=measured(q);tim['counter']+=time.monotonic()-t;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');rs.append(r);counts[arm]+=1
    if arm=='K0_BRANCH'and i<null_n:
     t=time.monotonic();qn=ownnull(q);tim['null']+=time.monotonic()-t;t=time.monotonic();rn=measured(qn);tim['counter_null']+=time.monotonic()-t;pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');rs.append(rn);counts[qn['id']]+=1
   if(i+1)%32==0:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',trials=i+1,elapsed=time.monotonic()-t0)
 validate(rs);z=tables(rs);save(stage.upper()+'_TABLES.json',z);save(stage.upper()+'_TIMING.json',dict(n=n,seconds=time.monotonic()-t0,components=dict(tim),counts=dict(counts)));save(stage.upper()+'_CHECKPOINT.json',clock(stage+'_complete'));return rs,z

def pilot():
 clock('stage2_before');assert load(P/'CONTROL_CHECKLIST.json')['status']=='DONE'
 if not state()['built']or not state()['powered']:save('PILOT_NOT_RUN.json',dict(reason='NOT_BUILT or UNPOWERED'));return
 rs,z=run_cohort('pilot',256,763120000,64);g=z['groups']['K0_BRANCH/all'];s=state();s['s2_lost']=g['gates']['S2_band']['exact95'][1]<.15;s['floors_lost']=not s['s2_lost']and g['events']['joint']['exact95'][1]<.03
 if s['s2_lost']or s['floors_lost']:s['complete']=True
 seal_state(s);n=load(P/'POWER.json')['allocation'];tim=load(P/'PILOT_TIMING.json');component={k:2*v*n/256*(2 if k in ('null','counter_null')else 1)for k,v in tim['components'].items()};forecast=sum(component.values())*1.15;allocation=dict(n=n,null_n=n//2,report_n=512,forecast_components_doubled=component,forecast_seconds=forecast,stage_cap_seconds=3600)
 if forecast>3600:allocation.update(report_n=0)
 if forecast/2>3600:allocation.update(n=1536,null_n=768,report_n=0)
 if allocation["n"]<n:s=state();s["powered"]=False;s["complete"]=True;seal_state(s)
 save('MAIN_ALLOCATION.json',allocation);save('PILOT_KILLS.json',dict(s2_upper=g['gates']['S2_band']['exact95'][1],joint_upper=g['events']['joint']['exact95'][1],s2_lost=s['s2_lost'],floors_lost=s['floors_lost']));clock('stage2_checkpoint')
def main():
 clock('stage3_before');s=state()
 if not s['powered']or s['s2_lost']or s['floors_lost']or not s['built']:save('MAIN_NOT_RUN.json',dict(reason='preceding frozen kill/power/build'));return
 a=load(P/'MAIN_ALLOCATION.json');rs,z=run_cohort('main',a['n'],763220000,a['null_n'],a['report_n']);s=state();s['complete']=a['n']>=1536;seal_state(s);save('MAP_VERDICT.json',finalizer(z));clock('stage3_checkpoint')
def true_windows(pt,minimum=16):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  index=collections.defaultdict(list)
  for a in range(OPEN[i],L[i]-minimum+1):index[tuple(pt[i][a:a+minimum])].append(a)
  for b in range(OPEN[j],L[j]-minimum+1):
   for a in index.get(tuple(pt[j][b:b+minimum]),[]):
    if a>OPEN[i]and b>OPEN[j]and pt[i][a-1]==pt[j][b-1]:continue
    n=minimum
    while a+n<L[i]and b+n<L[j]and pt[i][a+n]==pt[j][b+n]:n+=1
    if n<=23:out.append(dict(i=i,j=j,start=a,other_start=b,length=n))
 return out

def recall_row(q):
 truth=true_windows(q['pt']);hh=short(q['S']);cross=[h for h in truth if BLOCK[h['i']]!=BLOCK[h['j']]]
 def detected(h):return any(g['i']==h['i']and g['j']==h['j']and g['other_start']-g['start']==h['other_start']-h['start']and g['start']<=h['start']and g['start']+g['length']>=h['start']+h['length']for g in hh)
 def truehit(g):return any(g['i']==h['i']and g['j']==h['j']and g['other_start']-g['start']==h['other_start']-h['start']and min(g['start']+g['length'],h['start']+h['length'])-max(g['start'],h['start'])>=16 for h in cross)
 return dict(trial=q['trial'],id=q['id'],language=q['language'],T_short=len(hh),true_cross=len(cross),recovered=sum(detected(h)for h in cross),false_short=sum(not truehit(g)for g in hh),by_block_pair=dict(collections.Counter('-'.join(map(str,sorted((BLOCK[h['i']],BLOCK[h['j']]))))for h in truth)))

def shortstage():
 clock('stage4_before');native();path=G/'main/packets.jsonl'
 if not path.exists():run_cohort('short_fallback',1024,763400000,0);path=G/'short_fallback/packets.jsonl'
 rr=[];rec=[]
 for q in stream(path):
  if q['control']or q['id']not in ('K0','K0_BRANCH','R_6_3'):continue
  rr.append(dict(id=q['id'],trial=q['trial'],language=q['language'],source_hash=q['source_hash'],T_short=len(short(q['S']))));rec.append(recall_row(q))
 prose=[];prose_path=ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'
 for q in stream(prose_path):
  if q['control']or q['id']not in ('K0','K0_LOW','R_6_3'):continue
  prose.append(recall_row(q))
 from short_tables763 import summarize
 model=density_fit(rr);passed=all(v>=1 for m in model.values()for v in m['power_bits'].values());s=state();s.update(short_run=True,short_power=passed);seal_state(s)
 save('SHORT_TABLES.json',dict(status='PASS'if passed else'SHORT_WEAK',main=summarize(rec),prose_report_only=summarize(prose),iid=load(P/'IID_CONTROL.json'),power=model,conditional='pinned759 map source and public book order3 prior; prose-only transport descriptive'))
 save('SHORT_DENSITIES.json',model);save('generated/short_rows.json',rr);save('generated/recall_rows.json',rec);save('generated/prose_recall_rows.json',prose)
 # Immutable evaluation commitment, whether or not the gate passes.
 seal=dict(clock=clock('short_seal'),gate_passed=passed,threshold_bits=3,detector=dict(minimum=16,maximum=23,richness=2,literal_max_fraction=.25,same_offset=True,cross_blocks=True),row_sha256={f:sha(G/f)for f in ('short_rows.json','recall_rows.json','prose_recall_rows.json')},densities_sha256=sha(P/'SHORT_DENSITIES.json'),code={f:sha(P/f)for f in ('common763.py','extra763.cpp','stages763.py','io763.py','eye763.py','short_tables763.py')},exposed=['sites','map','bins','S2','share1.0','J(L)22..26'],raw_Eye_open_attempts=0)
 save('SHORT_SEAL.json',seal);save('STAGE4_CHECKPOINT.json',clock('stage4_complete',powered=passed))

def eyestage():
 clock('stage5_before');seal=load(P/'SHORT_SEAL.json');assert all(sha(P/f)==h for f,h in seal['code'].items());assert sha(P/'SHORT_DENSITIES.json')==seal['densities_sha256'];assert all(sha(G/f)==h for f,h in seal['row_sha256'].items())
 if not seal['gate_passed']:save('EYE_NOT_READ.json',dict(reason='SHORT_WEAK',open_attempts=0));return
 assert not(P/'EYE_SHORT.json').exists();native();save('EYE_OPEN_ATTEMPT.json',dict(open_attempts=1,UTC=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 # The sole raw Eye opening in this task. Never retain bodies or body hashes.
 with(ROOT/'data/derived/messages.json').open()as f:data=json.load(f)
 messages=data['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 seq=[messages[name]['values'][1:]for name in names]
 assert list(map(len,seq))==L
 hh=short(seq);small=[h for h in passages(seq,12)if BLOCK[h['i']]!=BLOCK[h['j']]and 12<=h['length']<=15];model=load(P/'SHORT_DENSITIES.json');x=len(hh);placements={}
 for lang,m in model.items():
  bi=int(np.searchsorted(m['bounds'],x,side='right'));placements[lang]=dict(bin=bi,log2_LR=m['log2_LR'][bi],arm_density={a:p[bi]for a,p in m['probabilities'].items()})
 result=dict(open_attempts=1,T_short=x,arm_placement_heldout={a:placement([r["T_short"]for r in load(G/"short_rows.json")if r["id"]==a and int(digest(["split763",r["source_hash"]]),16)%2==1],x)for a in ("K0","K0_BRANCH")},lengths12_15=len(small),involving_W2_or_W3=sum(h['i']in(3,5)or h['j']in(3,5)for h in hh),block_pairs=dict(collections.Counter('-'.join(map(str,sorted((BLOCK[h['i']],BLOCK[h['j']]))))for h in hh)),placement=placements,log2_LR=placements['all']['log2_LR'],usable=True)
 save('EYE_SHORT.json',result);del data,seq;clock('stage5_complete',T_short=x,log2_LR=result['log2_LR'])

def validate_all():
 clock('validation_before');native();out={};slow=[];replays=[];empty=G/'empty_rebuild';empty.mkdir(exist_ok=True)
 with Keys()as keys:
  for stage in ('pilot','main','short_fallback'):
   folder=G/stage
   if not folder.exists():continue
   sources={(s['trial'],s['w']):s for s in stream(folder/'sources.jsonl')};stored={(r['trial'],r['id']):r for r in stream(folder/'rows.jsonl')};panel=collections.Counter();replay_t={t for t,w in sources if w==2 and t<min(t for t,w in sources)+8};parents={};chars=nn=0
   for s in sources.values():S.hard_check(s['pt'],S.plan(s['w']))
   for q in stream(folder/'packets.jsonl'):
    r=measured(q);assert canon(r)==canon(stored[q['trial'],q['id']]);key=q['id'],q['language']
    if q['control']:
     p=parents[q['trial']];assert canon(ownnull(p))==canon(q);nn+=1
    else:
     chars+=physical(q)
     if q['id']=='K0_BRANCH':parents[q['trial']]=q
    if q['id']in ('K0','K0_BRANCH','R_6_3','K0_BRANCH_NULL')and panel[key]<8:
     a=slow_rank(q['S']);assert all(r[k]==v for k,v in a.items());assert canon(short(q['S']))==canon(short_slow(q['S']));panel[key]+=1;slow.append(dict(stage=stage,trial=q['trial'],id=q['id'],language=q['language']))
    if not q['control']and q['trial']in replay_t:
     s=sources[q['trial'],q['w']];fresh=S.generate(s['trial'],s['index'],s['w']);assert canon(s)==canon(fresh);kk=keys.call(s['A'],s['trial']);arm='K0_BRANCH'if q['id'].startswith('K0_BRANCH')else q['id'];rebuilt=packet(fresh,kk[arm],q['id'],stage);assert canon(rebuilt)==canon(q);replays.append(dict(stage=stage,trial=q['trial'],id=q['id'],source_hash=digest(fresh),packet_hash=digest(rebuilt)))
   rows=list(stored.values());rebuilt=tables(rows);assert canon(rebuilt)==canon(load(P/(stage.upper()+'_TABLES.json')));save(stage+'_tables.json',rebuilt,empty);out[stage]=dict(rows=len(rows),sources=len(sources),physical_characters=chars,nulls=nn,balanced_slow={str(k):v for k,v in panel.items()},table_hash=digest(rebuilt))
 rr=load(G/'short_rows.json');fit=density_fit(rr);assert canon(fit)==canon(load(P/'SHORT_DENSITIES.json'));save('short_densities.json',fit,empty)
 z=load(P/'MAIN_TABLES.json')if(P/'MAIN_TABLES.json').exists()else load(P/'PILOT_TABLES.json')if(P/'PILOT_TABLES.json').exists()else {};eye=load(P/'EYE_SHORT.json')if(P/'EYE_SHORT.json').exists()else None;v=finalizer(z,eye);save('VERDICT.json',v);(P/'VERDICT.txt').write_text(renderer(v));(empty/'verdict.txt').write_text(renderer(finalizer(z,eye)));assert(P/'VERDICT.txt').read_bytes()==(empty/'verdict.txt').read_bytes()
 save('VALIDATION.json',dict(status='PASS',stages=out,slow_panel=slow,seed_object_replays=replays,density_hash=digest(fit),Eye_read_again=False,empty_rebuild=True));clock('validation_complete',delivery=True)

if __name__=='__main__':globals()[sys.argv[1]]()
