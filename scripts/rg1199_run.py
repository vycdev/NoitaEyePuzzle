"""Frozen M1-3 R puzzle gate and one conditional Eye decode; no import reads Eye."""
from rg1199_harness import *
from rg1199_selector import *
from rg1199_sources import source_packet
def plant(seed,r,tag,lang,book=None):
 cfg=config(r);key,sig=draw(seed,cfg);pt,prov=source_packet(lang,seed,book=book);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';assert not ap.exists(),tag
 write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang));write(ip,dict(ct=ct))
 return dict(answer=pin(ap),packet=pin(ip),seed=seed,r=r,language=lang,book=book)
def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct;return out
def selected_output(o,cfg,ct,tag):
 q,s=select(o,cfg,ct)
 if q['status']=='SAT':
  op=G/f'outputs/selected_{tag}.json';assert not op.exists();write(op,q);s['selected_output']=pin(op)
 return q,s
def grade(o,a,tag):
 assert o['status']!='UNSAT','FAILED_CONTROL: known legal plant rejected'
 check(o,a['config'],a['ciphertext']);assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
 q,s=selected_output(o,a['config'],a['ciphertext'],tag)
 before=sum(x==y for rr,row in zip(o.get('plaintext',[]),a['plaintext'])for x,y in zip(rr,row))if o['status']=='SAT'else None
 after=sum(x==y for rr,row in zip(q.get('plaintext',[]),a['plaintext'])for x,y in zip(rr,row))if q['status']=='SAT'else None
 return dict(status=o['status'],before=before,after=after,exact=after==1027,equivalence_certified=q['status']=='SAT',both_keys_reencrypt_all_nine_bodies=q['status']=='SAT',gate_success=after is not None and after>=1007,seconds=o.get('seconds'),selection=s)
def null_grade(o,cfg,ct,tag):
 check(o,cfg,ct);q,s=selected_output(o,cfg,ct,tag)
 if q['status']!='SAT':return dict(status=q['status'],success=q['status']in('UNSAT','CAPPED'),readable=False,seconds=o.get('seconds'),selection=s,interpretation='Capped without output satisfies new1968; not an UNSAT certificate.')
 from rg1199_readability import score
 sf=score(q['plaintext']);return dict(status='SAT',success=not sf['accepted_v3'],readable=sf['accepted_v3'],score=sf,seconds=o.get('seconds'),selection=s)
def freeze():
 clock('stage1_freeze_before');assert read(R/'DEVELOPMENT1199.json')['status']=='PASS';assert read(R/'SYMMETRY_AUDIT1199.json')['status']=='PASS'
 old=read(ROOT/'results/phasem1_1196_20261108/FREEZE1196.json') # metadata only
 f=dict(host=3,engine='OLD',rung='R',cap_each=1800,model=config(3),binary=pin(G/'rg1199_old'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('rg1199_*'))],inherited_sources=read(R/'PINS1199.json')['sources'],selector=pin(R/'SELECTOR1199.json'),selector_tables=[pin(G/f'selector_{lang}.npy')for lang in ('EN','FI')],readability=pin(R/'READABILITY1199.json'),readability_rule_sha256=RULE,sources=pin(R/'SOURCES1199.json'),reservations=pin(R/'RESERVATIONS1199.json'),plant_seeds=list(range(1199400000,1199400004)),plant_books=[1661,120,10863,13662],languages=['EN','EN','FI','FI'],null_seeds=list(range(1199450000,1199450004)),order=[f'gate_{i}'+('_null'if kind else'')for i in range(4)for kind in(False,True)],null_law='Exactly OWNER_GATE1196: keep every body first49 and full histogram; independently shuffle tail49+.',success_rule='After S1199, >=3/4 plants >=1007/1027, all residuals certified by legal planted and returned keys reencryption of all9bodies. Nulls no A27v3 readable selected output; capped null without output passes(new1968), count UNSAT separately.3/4 marginal. Capped plant UNKNOWN, unsuccessful for gate.',separation='Procedural separate answer/input/output files under one executor; solver receives only config+ct+cap. No independent or OS-enforced answer blinding.',Eye_bytes_read=False,Eye_route=dict(packet_source=old['packet_source'],expected_sha256=SHA,order=NAMES,lengths=L,engine='OLD',rung='R',host=3,cap_rule='min(3600,remaining_seconds-1800), admission minimum1800. One Eye call only, in parallel null0 at equal cap; remaining nulls up to4 at same cap as time permits.',parent_seeds=list(range(1199500000,1199500004)),parent_law=old['parent_law'],null_builder=pin(ROOT/'scripts/rg1199_null.py'),null_native=pin(G/'independent.dylib'),readable_rule=RULE,counting_horizon=dict(paid_bits=config(3)['total_paid_bits'],cells=config(3)['first_moment_crossover']),prior_all9_exposure=old['prior_all9_exposure'],unexamined='Whether ciphertext-only frozen reflection-aware M1-3 R returns any full legal Eye plaintext and how matched structural nulls behave.'),tail=dict(pass_host=6,pass_cap=1800,fail_host=3,fail_cap=3600,seeds_start=1199600000,workers=2,admission='Full pair must fit before deadline minus20min; no long job submitted; output seal before answers; no extra Eye authorization.'))
 write(R/'DECODER_FREEZE1199.json',f);write(R/'GATE_FREEZE1199.json',f);clock('stage1_complete');checkpoint('stage1 symmetry selector development PASS DECODER_FREEZE1199 GATE_FREEZE1199 before plants')
 write(G/'pinned/GATE_COMMIT1199.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'GATE_FREEZE1199.json')))
def verify_freeze(name,commit_name):
 f=read(R/name);fp=read(G/f'pinned/{commit_name}');assert fp['freeze']==pin(R/name)
 subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',fp['commit'],'origin/main']).returncode==0
 for p in f['code']+f['inherited_sources']+[f['binary']]+f['selector_tables']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 return f,fp
def gate():
 clock('stage2_start');f,fp=verify_freeze('GATE_FREEZE1199.json','GATE_COMMIT1199.json');assert remaining()>7250
 pp=[plant(seed,3,f'gate_{i}',f['languages'][i],f['plant_books'][i])for i,seed in enumerate(f['plant_seeds'])]
 specs=[];meta=[]
 # Read only packets here; no answer is opened until every raw output is sealed.
 for i,p in enumerate(pp):
  ct=read(ROOT/p['packet']['path'])['ct']
  for isnull in(False,True):
   data=null(ct,f['null_seeds'][i])if isnull else ct;tag=f'gate_{i}'+('_null'if isnull else'');spec=dict(config=config(3),ct=data,engine='OLD');specs.append((spec,1800,tag));meta.append(dict(plant=i,isnull=isnull,answer=p['answer'],tag=tag))
 write(R/'GATE_INPUT_SEAL1199.json',dict(packets=pp,all_before_decode=True,freeze=pin(R/'GATE_FREEZE1199.json'),freeze_commit=fp['commit']))
 oo=[]
 for j in range(0,8,2):
  clock('stage2_pair_before',pair=j//2);oo.extend(batch(specs[j:j+2]));write(R/f'GATE_PARTIAL_SEAL_{j//2}1199.json',dict(outputs=oo,answers_not_opened=True))
  checkpoint(f'stage2 sealed interleaved plant null pair{j//2}, no answers opened')
 write(R/'GATE_OUTPUT_SEAL1199.json',dict(outputs=oo,all8sealed_before_answers=True))
 grades=[]
 for o,m,(spec,cap,tag)in zip(oo,meta,specs):
  grades.append(null_grade(o,config(3),spec['ct'],tag)if m['isnull']else grade(o,read(ROOT/m['answer']['path']),tag))
 pg=grades[::2];ng=grades[1::2];n=sum(x['gate_success']for x in pg);passed=n>=3 and all(x['success']for x in ng)
 write(R/'OWNER_GATE1199.json',dict(status='PASS'if passed else'FAIL',rung='R',host=3,engine='OLD',cap_each=1800,plant_successes=n,before=[x['before']for x in pg],after=[x['after']for x in pg],plant_grades=pg,null_grades=ng,null_UNSAT_count=sum(x['status']=='UNSAT'for x in ng),null_readable_count=sum(x['readable']for x in ng),marginal=passed and n==3,all8sealed_before_answers=True,gate_authorizes_one_R_Eye=passed,outputs=oo))
 clock('stage2_complete',passed=passed,successes=n);checkpoint('stage2 fresh sealed owner gate result and paired legal equivalence certificates')
 return passed
def pre_eye_freeze():
 clock('stage3_freeze_before');f,fp=verify_freeze('GATE_FREEZE1199.json','GATE_COMMIT1199.json');assert read(R/'OWNER_GATE1199.json')['status']=='PASS'
 cap=min(3600,math.floor(remaining()-1800));assert cap>=1800,('GENUINE_TIME_LIMIT',cap)
 f=f|dict(gate_result=pin(R/'OWNER_GATE1199.json'),Eye_cap_seconds=cap,Eye_bytes_read=False,FREEZE1199_before_Eye_bytes=True)
 write(R/'FREEZE1199.json',f);checkpoint('FREEZE1199 passed R gate cap selector null builder before any Eye bytes')
 write(G/'pinned/FREEZE_COMMIT1199.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'FREEZE1199.json')))
def eye():
 clock('stage3_start');f,fp=verify_freeze('FREEZE1199.json','FREEZE_COMMIT1199.json');assert read(R/'OWNER_GATE1199.json')['gate_authorizes_one_R_Eye']
 # First actual Eye byte access: gate result and full freeze already pushed.
 raw=Path(f['Eye_route']['packet_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ep=G/'inputs/Eye_cached.json';assert not ep.exists();ep.write_bytes(raw);x=read(ep);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
 write(R/'EYE_ACCESS1199.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=fp['commit'],freeze_pushed_before_access=True,packet=pin(ep)))
 cap=f['Eye_cap_seconds'];rows=[]
 def make_parent(i):
  ip=G/f'inputs/parent_build_{i}.json';op=G/f'outputs/parent_built_{i}.json';write(ip,dict(parent=ct,seed=f['Eye_route']['parent_seeds'][i]));m=child(['scripts/rg1199_null.py',ip,op],60,f'parent_build_{i}');assert m['reason']=='EXIT';p=read(op);assert p['status']=='PASS';write(R/f'PARENT_CERT_{i}1199.json',dict(input=pin(ip),output=pin(op),certificate=p['certificate'],seed_replayed=p['seed_replayed']));return p['ciphertext']
 packets=[('Eye',ct),('null0',make_parent(0))]
 def solve_pair(packets):
  oo=batch([(dict(config=config(3),ct=data,engine='OLD'),cap,'eye_'+label)for label,data in packets]);write(R/f'EYE_OUTPUT_SEAL_{len(rows)}1199.json',dict(outputs=oo,sealed_before_readability=True))
  for(label,data),o in zip(packets,oo):
   check(o,config(3),data);q,s=selected_output(o,config(3),data,'eye_'+label);row=dict(label=label,status=o['status'],seconds=o['seconds'],cap_seconds=cap,selection=s,solved_horizon=o.get('solved_horizon',0),output=o.get('output'),counting_horizon=f['Eye_route']['counting_horizon'],readable=False)
   if o['status']=='SAT':
    from rg1199_readability import score
    row['score']=score(q['plaintext']);row['readable']=row['score']['accepted_v3'];members=[('identity',o)]+([('reflection',reflect(o))]if o['key']['power']==1 else[])
    row['class_texts']={name:{n:''.join(ABC[v]for v in rr)for n,rr in zip(NAMES,z['plaintext'])}for name,z in members}
   rows.append(row)
  write(R/'EYE1199.json',dict(rows=rows,one_Eye_call=True,readable_Eye=any(x['label']=='Eye'and x['readable']for x in rows)))
  clock('stage3_pair_complete',statuses=[(x['label'],x['status'])for x in rows]);checkpoint('stage3 frozen Eye and structural null outcomes with physical replay')
 solve_pair(packets)
 for inds in([1,2],[3]):
  if remaining()<cap+1260:break
  solve_pair([(f'null{i}',make_parent(i))for i in inds])
 clock('stage3_complete');checkpoint('stage3 complete frozen Eye null census')
def tail():
 clock('stage4_start');passed=read(R/'OWNER_GATE1199.json')['status']=='PASS';r=6 if passed else 3;cap=1800 if passed else 3600;rows=[];wave=0
 if not passed:
  gate=read(R/'OWNER_GATE1199.json');write(R/'FAILURE_DIAGNOSIS1199.json',dict(rows=[dict(plant=i,status=x['status'],before=x['before'],after=x['after'],cause='Capped: UNKNOWN, no model rejection'if x['status']=='CAPPED'else'Legal ciphertext-equivalent naming below98%'if not x['gate_success']else'PASS',selection=x['selection'])for i,x in enumerate(gate['plant_grades'])],nulls=gate['null_grades'],no_gate_regrade=True))
 while remaining()>cap+1230:
  clock('stage4_wave_before',wave=wave,r=r,cap=cap)
  pp=[plant(1199600000+2*wave+i,r,f'tail_{wave}_{i}',lang)for i,lang in enumerate(('EN','FI'))];specs=[dict(config=config(r),ct=read(ROOT/p['packet']['path'])['ct'],engine='OLD')for p in pp]
  write(R/f'TAIL_INPUT_SEAL_{wave}1199.json',dict(packets=pp,cap_each=cap,all_before_decode=True,gate_credit=False))
  oo=batch([(s,cap,f'tail_{wave}_{i}')for i,s in enumerate(specs)]);write(R/f'TAIL_OUTPUT_SEAL_{wave}1199.json',dict(outputs=oo,both_sealed_before_answers=True))
  for i,(o,p)in enumerate(zip(oo,pp)):
   g=grade(o,read(ROOT/p['answer']['path']),f'tail_{wave}_{i}');rows.append(dict(wave=wave,r=r,cap_each=cap,language=p['language'],seed=p['seed'],grade=g,output=o.get('output')))
  write(R/'ABSORBING_TAIL1199.json',dict(rows=rows,gate_credit=False,additional_Eye_authorization=False));clock('stage4_wave_complete',wave=wave);checkpoint(f'stage4 fresh M1-{r} R pair{wave} sealed grades');wave+=1
 write(R/'ABSORBING_TAIL1199.json',dict(rows=rows,gate_credit=False,additional_Eye_authorization=False,stop_utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_seconds=remaining(),next_full_pair_fits=False,cap_each=cap))
 clock('stage4_complete');checkpoint('stage4 measured synthetic solve distribution complete')
if __name__=='__main__':
 {'freeze':freeze,'gate':gate,'pre_eye_freeze':pre_eye_freeze,'eye':eye,'tail':tail}[sys.argv[1]]()
