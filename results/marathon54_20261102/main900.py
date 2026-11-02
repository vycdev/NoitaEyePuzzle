"""Frozen fresh main and one conditional committed Eye read; never an Eye fit."""
from runtime900 import *
from generate900 import trial,packet
from stats900 import *
def generate(text):
 setup();fr=read(D/'FREEZE.json');assert fr['main_authorized'],'binding main gate'
 checkpoint('stage4_'+text+'_before');tic=time.monotonic();machines=set()
 if fr['passing']['KW']:machines.update(CONTRASTS['KW']+CONTRASTS['KW_DOOR'])
 if fr['passing']['SMALL']:machines.update(CONTRASTS['SMALL'])
 machines=sorted(machines);folder=G/'main';folder.mkdir(exist_ok=True)
 jobs=[dict(trial=trial('main',text,i,m),A=27 if i%2==0 else 30)for i in range(1024)for m in machines if m in ('K_N1','W_N1')]
 if jobs:bases(jobs,'main_'+text+'_keys')
 with(folder/(text+'.jsonl')).open('x')as f,(folder/(text+'_audit.jsonl')).open('x')as af:
  for i in range(1024):
   ss={a:source(text,seed('source','main',text,a,i),i)for a in (0,1)}
   for m in machines:
    a=0 if m in ('I_ARC','W_N1','AW03_A22')else 1;r,k,pt=packet(ss[a],m,'main',text,i);r['split']='test';f.write(canon(r)+'\n')
    if i<16:af.write(canon(dict(row=r,key=k,pt=pt))+'\n')
   if i%128==127:checkpoint('stage4_'+text+'_progress',completed=i+1,seconds=time.monotonic()-tic)
   assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12500,'science closeout reserve'
 write(D/('MAIN_'+text+'_GEN.json'),dict(packets=1024*len(machines),machines=machines,seconds=time.monotonic()-tic,plan_pins=PLAN_PINS))
 checkpoint('stage4_'+text+'_complete')
def holm(items):
 ordered=sorted(items,key=lambda x:x['p']);run=0.;n=len(ordered)
 for i,r in enumerate(ordered):run=max(run,min(1.,(n-i)*r['p']));r['Holm_p']=run
 return items
def analyze():
 checkpoint('stage4_analysis_before');fr=read(D/'FREEZE.json');assert fr['main_authorized'];ct=read(D/'CONTROLS.json')
 assert sha(ROOT/fr['density_store']['path'])==fr['density_store']['sha256'];models=read(ROOT/fr['density_store']['path'])
 rs=list(itertools.chain.from_iterable(rows(G/'main'/(t+'.jsonl'))for t in ('SB3L','FSL')));validate(rs,ct)
 output=[]
 for c in ('KW','KW_DOOR','SMALL'):
  names=fr['passing']['KW'if c.startswith('KW')else'SMALL']
  for name in names:
   j=NAMES.index(name)
   for text in ('SB3L','FSL'):
    groups=[[r['features'][j]for r in rs if r['text']==text and r['machine']==m]for m in CONTRASTS[c]];assert all(len(v)==1024 for v in groups)
    model=models[c][text][name];a,b=map(lambda z:score(z,model),groups);test=mannwhitneyu(a,b,alternative='two-sided',method='asymptotic');output.append(dict(contrast=c,text=text,observable=name,AUC=auc(a,b),p=float(test.pvalue),n_arm=1024,power_negative=float(np.mean(a<=-2)),power_positive=float(np.mean(b>=2))))
 holm(output)
 separating={}
 for c in ('KW','SMALL'):
  separating[c]=[name for name in fr['passing'][c]if all(r['AUC']>=.75 and r['Holm_p']<=.05 for r in output if r['observable']==name and r['contrast']in(['KW','KW_DOOR']if c=='KW'else['SMALL']))]
 passes={c:bool(v)for c,v in separating.items()};chosen={c:next(k for k in fr['candidate_order'][c]if k in separating[c])for c in separating if separating[c]}
 out=dict(status='COMPLETE',tables=output,separator=passes,separating_names=separating,chosen=chosen,Holm_family=len(output),packet_rows=len(rs),labels_before_placement={c:final_label(rs,ct,dict(separator=passes[c]))for c in passes},raw_eye_reads=0)
 write(D/'MAIN.json',out);write(D/'MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_sha256=sha(D/'FREEZE.json'),main_sha256=sha(D/'MAIN.json'),row_pins={t:sha(G/'main'/(t+'.jsonl'))for t in ('SB3L','FSL')},raw_eye_reads=0))
 checkpoint('stage4_main_sealed',separator=passes);return out
def parse_eye(raw):
 d=json.loads(raw)
 # Historical committed schema is authenticated before any values are computed.
 if isinstance(d,dict)and isinstance(d.get('messages'),dict):
  body_names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
  S=[d['messages'][n]['values'][1:]for n in body_names]
  assert list(map(len,S))==L,'Eye framing'
  assert all(type(a)is int and 0<=a<83 for v in S for a in v),'Eye symbols'
  return S
 if isinstance(d,dict):
  if 'messages'in d:d=d['messages']
  else:d=list(d.values())
 S=[]
 for row in d:
  if isinstance(row,dict):
   values=row.get('values',row.get('data',row.get('symbols',row.get('message'))))
   if values is None:
    # data/derived/messages.json uses c0/c1 in its committed schema.
    if 'c1'in row:values=row['c1']
    else:raise ValueError('committed message schema unavailable')
  else:values=row
  S.append(list(values))
 if list(map(len,S))==[n+1 for n in L]:S=[v[1:]for v in S]
 assert list(map(len,S))==L,'Eye framing';assert all(isinstance(a,int)and 0<=a<83 for v in S for a in v),'Eye symbols'
 return S
def placement():
 fr=read(D/'FREEZE.json');main=read(D/'MAIN.json');ct=read(D/'CONTROLS.json')
 if not any(main['separator'].values()):
  out=dict(status='NOT_RUN',blocker='fresh main failed separator gate',raw_eye_reads=0,raw_eye_hashes=0,LR_bits=None,LR95=None);write(D/'EYE_PLACEMENT.json',out);return out
 checkpoint('eye_before_single_committed_read')
 for name,h in fr['pins'].items():assert sha(D/name)==h,('changed freeze pin',name)
 assert sha(D/'FREEZE.json')==read(D/'MAIN_SEAL.json')['freeze_sha256']
 lock=D/'EYE_ACCESS_LOCK.json';fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 os.write(fd,b'{"state":"read_started"}\n');os.close(fd)
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 raw=subprocess.check_output(['git','show',commit+':data/derived/messages.json'],cwd=ROOT)
 binding=dict(receipt='data/derived/messages.json',commit=commit,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),committed=True,freeze_verified=True,raw_reads=1)
 # Persist bytes' provenance even if schema validation rejects the computation.
 write(lock,binding);S=parse_eye(raw);ev=measure(S);del raw,S
 write(D/'EYE_VECTOR.json',dict(binding=binding,values=dict(zip(NAMES,ev)),computation_count=1))
 rs=list(itertools.chain.from_iterable(rows(G/'main'/(t+'.jsonl'))for t in ('SB3L','FSL')));out={}
 for c in ('KW','KW_DOOR','SMALL'):
  parent='KW'if c.startswith('KW')else'SMALL'
  if not main['separator'][parent]:continue
  name=main['chosen'][parent];j=NAMES.index(name);val=ev[j]
  arrays=[[np.array([r['features'][j]for r in rs if r['machine']==m and r['text']==t])for t in ('SB3L','FSL')]for m in CONTRASTS[c]]
  ref=[np.r_[z[0][:512],z[1][:512]]for z in arrays];cal=[np.r_[z[0][512:],z[1][512:]]for z in arrays];both=[np.r_[*z]for z in arrays];model=fit(*ref);h=model['bandwidth'];depth=[];supports=[]
  for arm in (0,1):
   ld=float(logdensity([val],ref[arm],h)[0]);cd=logdensity(cal[arm],ref[arm],h);rank=(1+int(np.sum(cd<=ld)))/(1+len(cd));bounds=np.quantile(both[arm],[.0025,.9975]).tolist();supports.append(bounds);depth.append(dict(reference_packets=len(ref[arm]),calibration_packets=len(cal[arm]),two_sample_density_typicality=rank,shared_reference=True,iid_uniform_claim=False,Eye_log_density=ld))
  point=float(score([val],model)[0]);rng=np.random.default_rng(seed('Eye-bootstrap',c,name));boots=[]
  for rep in range(2000):
   ar=[np.r_[*(z[rng.integers(0,len(z),len(z))]for z in [arrays[a][t][:512]for t in (0,1)])]for a in (0,1)];bw=h*rng.uniform(.8,1.25);boots.append(float((logdensity([val],ar[1],bw)[0]-logdensity([val],ar[0],bw)[0])/math.log(2)))
  ci=np.quantile(boots,[.025,.975]).tolist();outside=all(val<lo or val>hi for lo,hi in supports)
  e=dict(binding,LR_bits=point,LR95=ci,outside_both=outside);label=final_label(rs,ct,dict(separator=True),e)
  out[c]=dict(observable=name,Eye_value=val,LR_bits=point,LR95=ci,positive_arm=CONTRASTS[c][1],negative_arm=CONTRASTS[c][0],support995=supports,placement=depth,outside_both=outside,bandwidth=h,label=label)
 labels={}
 for c in ('KW','SMALL'):
  if not main['separator'][c]:labels[c]=dict(label='NO_SEPARATOR');continue
  labels[c]=out[c]['label']
  if c=='KW':
   a,b=out['KW'],out['KW_DOOR']
   if a['label']['label']=='SEPARATOR_PLACES_EYE'and(b['label']['label']!='SEPARATOR_PLACES_EYE'or a['LR_bits']*b['LR_bits']<=0):labels[c]=dict(label='SEPARATOR_EYE_MIDDLE',reason='door placement not decisive in same direction')
 result=dict(status='COMPLETE',raw_eye_reads=1,raw_eye_hashes=1,new_scalar_computations=1,binding=binding,contrasts=out,labels=labels,bootstrap_replicates=2000,bandwidth_multipliers=[.8,1.25],no_Eye_fitting=True)
 write(D/'EYE_PLACEMENT.json',result);checkpoint('eye_placement_complete',labels=labels);return result
if __name__=='__main__':
 if sys.argv[1]=='generate':generate(sys.argv[2])
 else:globals()[sys.argv[1]]()
