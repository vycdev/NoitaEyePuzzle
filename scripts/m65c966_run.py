"""Post-pilot legality-only M65 completion. No original runner is invoked."""
from m65c966_common import *
import m65_models as M
import m65_search as S
import m65_supplement as X
from m65_source import fetch,packet
from m65_nulls import null904
from m65_verify import certcheck,provenance
import numpy as np

MODELS=['MV2','MVA','G28','SG12','MVX']
BOOKS={'PILOT':[102,108],'GATE':[111,119,123,128]}

def encode(m,k,p):return X.encode(k,p)if m=='MVX'else M.encode(m,k,p)
def decode(m,k,c):return X.decrypt(k,c)if m=='MVX'else M.decode(m,k,c)
def indecrypt(m,k,c):return X.decrypt(k,c,True)if m=='MVX'else S.independent_decrypt(m,k,c)
def inencrypt(m,k,p):
 if m!='MVX':return S.independent_encrypt(m,k,p)
 # Independent face trajectories for the supplemental machine.
 u,v,d,q=k;out=[];rank=M.order(u,v)
 for text in p:
  pos={y:(i-q)%83 for i,y in enumerate(M.deck(u,v))};h=d;row=[]
  for c in text:
   a=ABC.index(c);r=rank.index(a);row.append(next(y for y,s in pos.items()if s==2*r))
   P=X.action(d,h,r);iv={s:i for i,s in enumerate(P)};pos={y:iv[s]for y,s in pos.items()};h=0 if a==26 else(2*h+a//3+1)%3
  out.append(row)
 return out

def science_pins():
 names=['m65c966_common.py','m65c966_run.py','m65_models.py','m65_search.py','m65_source.py','m65_nulls.py','m65_verify.py','m65_native.cpp','m65_supplement.py','m65_supplement_native.cpp','m64_pin_basenull_kernel.cpp','m64_pin_basenull_detect.cpp']
 return {'scripts/'+n:sha(ROOT/'scripts'/n)for n in names}

def freeze():
 assert read(R/'STAGE0.json')['label']=='CONTROLS_PASS'
 assert not(R/'LEGALITY_RULE966.json').exists()
 old=read(ROOT/'results/marathon65_20261103/SOURCES.json');excluded=set(old['excluded'])|{r['book']for r in old['books']}
 assert not excluded.intersection(sum(BOOKS.values(),[]))
 rule=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage_start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),post_pilot_rule_change=True,historical_results_preserved=True,reason='963 stopped these five on a full-text-v3 scorer rejection despite a complete legal planted decode. New fresh books/seeds only; no retrospective grade change.',models=MODELS,domain=181521,bits=math.log2(181521),acceptance='LEGALITY ONLY. Complete exhaustive model fibre; every returned key physically reencrypts all1027 symbols. Numeric lexicographically smallest legal key is selected without a language score or source lookup. A unique legal text must be exact.',equivalence='Two complete texts are ciphertext-equivalent iff each has a complete key in this SAME frozen paid domain and each reencrypts to exactly the same entire nine-body ciphertext. Certify every distinct returned text by independent physical reencryption. More than one uncertified/inequivalent text means LEGALITY_LOOSE and no gate. Character diameter is separately reported; equivalence does not waive98% recovery.',pilot='Fresh2 plants and2 block-preserving nulls per machine;2/2 selected >=98%, every residual certified equivalent, unique text exact, no caps, all nulls0 legal keys, at least one shortened null depth component.',gate='Fresh4 plants+4 nulls per eligible machine;>=3/4 at98%+proven equivalence, unique text exact, every null0legal, every legal key reencryption, no caps. All phase outputs sealed before answers opened.',books=BOOKS,excluded_books=sorted(excluded),source_inventory_sha256=sha(ROOT/'results/marathon65_20261103/SOURCES.json'),seed='PILOT source966100000/key966110000/null966120000; GATE source966200000/key966210000/null966220000; each+100*j+i in original five-machine order; no rerolls.',framing=dict(lengths=L,opening_forks=TREE,copies='18 shifted34-character pairs; inherited map-framed source; normalized English natural prose windows with artificial seams'),solver='Unchanged963 exhaustive integer inverse-position census and separate reversed forward-deck census;900seconds per call,10000key capacity; no LM calculation, acceptance, ranking or pruning.',pins=science_pins(),budget=dict(stage1_awake_seconds=4500,total_awake_seconds=14400,total_summed_machine_seconds=12000,numerical_workers=1),null_law='Unchanged904/759 block-preserving law; synthetic extra18pairs; Eye detector-only. Independent certification. No uniform-mixing claim.',sealing='Separate input/output and evaluator-answer files, same executor procedural separation only. All outputs sealed before any phase grading.',eye='Only passing machines: pushed EYE_RUN966_M65C.md before array access;4certified parent nulls per pass, seeds966900000+4*j+i in passing original order, then exactly one Eye call; any legal key EYE_CANDIDATE irrespective of readability.16report nulls966910000+100*j+i gives20total; descriptive only.')
 write(R/'LEGALITY_RULE966.json',rule);clock('stage1_legality_freeze_checkpoint')

def setup():
 rule=read(R/'LEGALITY_RULE966.json')
 for p,h in rule['pins'].items():assert sha(ROOT/p)==h
 for target,src in [('census963.dylib',['m65_native.cpp']),('supplementMVX.dylib',['m65_supplement_native.cpp']),('null956.dylib',['m64_pin_basenull_kernel.cpp','m64_pin_basenull_detect.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*['scripts/'+s for s in src],'-o',str(G/target)],check=True)
 records=[fetch(b)for b in sum(BOOKS.values(),[])]
 assert len({r['normalized_sha256']for r in records})==6
 write(R/'SOURCES.json',dict(books=records,stages=BOOKS,excluded=rule['excluded_books'],preflight_before_generation=True))
 write(R/'BINARY_PINS.json',{n:sha(G/n)for n in ['census963.dylib','supplementMVX.dylib','null956.dylib']})
 clock('stage1_source_setup_checkpoint',books=[r['title']for r in records])

def assertpins():
 rule=read(R/'LEGALITY_RULE966.json')
 for p,h in rule['pins'].items():assert sha(ROOT/p)==h,(p,'SOURCE_CHANGED')
 for n,h in read(R/'BINARY_PINS.json').items():assert sha(G/n)==h
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(rule['stage_start_utc'])).total_seconds()
 assert elapsed<4500,'Stage1 awake cap'

def solve(inp):
 assertpins();m=inp['model'];ct=inp['ciphertext']
 if m=='MVX':a=X.census(ct);b=X.census(ct,True);a['keys_tested']=a.pop('visited');b['keys_tested']=b.pop('visited');a.update(status='EXHAUSTIVE',cap=0);b.update(status='EXHAUSTIVE',cap=0)
 else:a=S.census(inp);b=S.census(inp,True)
 for field in ['domain','keys_tested','legal','keys','depths','status','cap']:assert a[field]==b[field],(m,field)
 assert a['status']=='EXHAUSTIVE'and a['domain']==a['keys_tested']==181521
 keys=a.pop('keys');rows=[];t=time.monotonic()
 for k in keys:
  p=decode(m,k,ct);assert p is not None and indecrypt(m,k,ct)==p
  assert encode(m,k,p)==inencrypt(m,k,p)==ct
  rows.append(dict(key=k,plaintext=p,text_sha256=digest(p),independent_reencrypts_1027=True))
 a.update(candidates=rows,selected=0 if rows else None,accepted_indices=list(range(len(rows))),independent_recount={k:v for k,v in b.items()if k!='keys'},all_legal_keys_independently_verified=True,selection='numeric smallest complete legal key, no scorer')
 charge('physical_verify_'+m,time.monotonic()-t);return a

def phase(kind):
 assertpins();pilot=kind=='PILOT';n=2 if pilot else 4
 models=MODELS if pilot else[r['model']for r in read(R/'PILOT_RESULTS.json')['rows']if r['label']=='LEGAL_PILOT_RECOVERS']
 base=966100000 if pilot else 966200000
 write(R/f'{kind}_FREEZE.json',dict(models=models,books=BOOKS[kind],source_seed=base,key_seed=base+10000,null_seed=base+20000,rule_sha256=sha(R/'LEGALITY_RULE966.json'),before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 names=[];commit=[];certs=[]
 for m in models:
  j=MODELS.index(m)
  for i,bid in enumerate(BOOKS[kind]):
   off=100*j+i;k=M.drawkey(m,base+10000+off);src=packet(m,bid,base+off,k);ct=encode(m,k,src['plaintext']);validate_framing(ct);assert provenance(src)==1027;assert inencrypt(m,k,src['plaintext'])==ct
   nn,cert=null904(ct,base+20000+off,src['pairs']);assert nn is not None,('NULL_BUILD_BLOCKED',m,i);certcheck(ct,nn,cert,src['pairs']);name=f'{kind}_{m}_{i}'
   write(G/'answers'/f'{name}.json',dict(key=k,source=src))
   for suf,ci in [('',ct),('_NULL',nn)]:write(G/'inputs'/f'{name+suf}.json',dict(model=m,ciphertext=ci));names.append(name+suf)
   commit.append(dict(label=name,input_sha256=sha(G/'inputs'/f'{name}.json'),null_sha256=sha(G/'inputs'/f'{name}_NULL.json'),answer_sha256=sha(G/'answers'/f'{name}.json')));certs.append(dict(label=name,certificate=cert))
 write(R/f'{kind}_INPUT_COMMITMENT.json',dict(rows=commit,before_search=True));write(R/f'{kind}_NULL_CERTIFICATES.json',dict(rows=certs))
 seals=[]
 for name in names:
  path=G/'outputs'/f'{name}.json';assert not path.exists();o=solve(read(G/'inputs'/f'{name}.json'));write(path,o);seals.append(dict(label=name,sha256=sha(path)));clock(kind.lower()+'_call_checkpoint',label=name,legal=o['legal'])
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,all_sealed_before_answer_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 grade(kind,models,n)

def grade(kind,models,n):
 for row in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256']
 rows=[];certs=[]
 for m in models:
  cases=[];loose=False
  for i in range(n):
   name=f'{kind}_{m}_{i}';o=read(G/'outputs'/f'{name}.json');nn=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');pt=ans['source']['plaintext'];sel=o['candidates'][0]if o['candidates']else None
   assert inencrypt(m,ans['key'],pt)==inp['ciphertext']
   distinct={c['text_sha256']for c in o['candidates']};cert=all(c['independent_reencrypts_1027']for c in o['candidates']);loose|=not cert
   residual=[];correct=0
   if sel:
    for b,(a,z)in enumerate(zip(pt,sel['plaintext'])):
     for t,(x,y)in enumerate(zip(a,z)):
      if x==y:correct+=1
      else:residual.append([b,t,x,y])
   unique=len(distinct)==1
   quals=bool(sel and correct>=math.ceil(.98*1027)and cert and(not unique or correct==1027))
   alternatives=[sum(x!=y for a,z in zip(pt,c['plaintext'])for x,y in zip(a,z))for c in o['candidates']]
   case=dict(case=i,book=BOOKS[kind][i],legal=o['legal'],distinct_texts=len(distinct),unique_text=unique,correct=correct,denominator=1027,qualifies=quals,exact=correct==1027,residual_count=len(residual),every_residual_equivalent=bool(sel and cert),null_legal=nn['legal'],null_ok=nn['legal']==0,plant_depths=o['depths'],null_depths=nn['depths'],discriminates=any(x<y for x,y in zip(nn['depths'],L)),max_alternative_errors=max(alternatives,default=None),tightness='one independently certified model-ciphertext fibre'if cert else'uncertified alternative')
   cases.append(case)
   certs.append(dict(label=name,planted_key=ans['key'],selected_key=sel['key']if sel else None,residual=residual,ciphertext_sha256=digest(inp['ciphertext']),all_distinct_texts_certified_same_ciphertext=cert,legal_keys=[c['key']for c in o['candidates']]))
  count=sum(c['qualifies']for c in cases);ok=count>=(2 if kind=='PILOT'else 3)and all(c['null_ok']for c in cases)and not loose and(kind!='PILOT'or all(c['discriminates']for c in cases))
  label='LEGALITY_LOOSE'if loose else('LEGAL_PILOT_RECOVERS'if ok else'PILOT_FAILS')if kind=='PILOT'else('GATE_PASSES'if ok else'GATE_FAILS')
  rows.append(dict(model=m,label=label,plant_passes=count,cases=cases));clock(kind.lower()+'_grade_checkpoint',model=m,label=label,correct=[c['correct']for c in cases])
 write(R/f'{kind}_RESULTS.json',dict(rows=rows));write(R/f'{kind}_EQUIVALENCE_CERTIFICATES.json',dict(rows=certs))

def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()

def eyefreeze():
 models=[r['model']for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES']
 fr=dict(models=models,rule_sha256=sha(R/'LEGALITY_RULE966.json'),gate_sha256=sha(R/'GATE_RESULTS.json'),pins=science_pins(),binary_pins=read(R/'BINARY_PINS.json'),packet_path=read(R/'STAGE0.json')['packet_path'],packet_sha256=read(R/'STAGE0.json')['packet_sha256'],control_seeds='966900000+4*j+i, j in listed passing order, i0..3',report_seeds='966910000+100*j+i,i0..15',null_law='Unchanged904/759 detector-only,4control+16report; independently certify all before respective search',run='One exhaustive Eye call with independent reverse recount per gate pass, after4empty certified controls. Any complete legal key means EYE_CANDIDATE; quote full text and independent physical decrypt/reencryption; stop new searches. No fitting or scorer.',prior='All-nine earlier empties and shared openings/copies already known; no held-out confirmation. Depths report-only.',before_eye_array_access=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'EYE_FREEZE.json',fr);(R/'EYE_RUN966_M65C.md').write_text('# Frozen legality-only Marathon65 completion Eye runs\n\n'+json.dumps(fr,indent=2)+'\n')
 clock('stage1_eye_protocol_checkpoint',models=models)

def eyeprepare():
 pushed(R/'EYE_RUN966_M65C.md');fr=read(R/'EYE_FREEZE.json');raw=(ROOT/fr['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['packet_sha256'];ct=json.loads(raw)['ciphertext'];validate_framing(ct)
 write(G/'inputs/EYE_PARENT.json',dict(ciphertext=ct));write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_pushed=True,raw_reads=0,packet_sha256=fr['packet_sha256']))
 certs=[]
 for j,m in enumerate(fr['models']):
  for i in range(4):
   seed=966900000+4*j+i;nn,c=null904(ct,seed);assert nn is not None;certcheck(ct,nn,c);name=f'EYE_{m}_CONTROL{i}';write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=nn));certs.append(dict(model=m,label=name,certificate=c))
 write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));(R/'EYE_RUN966_M65C.md').write_text('# Frozen legality-only Marathon65 completion Eye runs\n\n'+json.dumps(fr,indent=2)+'\n\nCertificates: EYE_NULL_CERTIFICATES.json SHA256 '+sha(R/'EYE_NULL_CERTIFICATES.json')+'; all4per machine independently checked before search.\n')
 clock('stage1_eye_null_certificate_checkpoint',count=len(certs))

def eyerun():
 pushed(R/'EYE_RUN966_M65C.md');pushed(R/'EYE_NULL_CERTIFICATES.json');fr=read(R/'EYE_FREEZE.json');ct=read(G/'inputs/EYE_PARENT.json')['ciphertext'];rows=[];seals=[];depths=[];certs=[]
 for j,m in enumerate(fr['models']):
  nulls=[]
  for i in range(4):
   name=f'EYE_{m}_CONTROL{i}';outpath=G/'outputs'/f'{name}.json';assert not outpath.exists();o=solve(read(G/'inputs'/f'{name}.json'));write(outpath,o);seals.append(dict(label=name,sha256=sha(outpath)));nulls.append(dict(seed=966900000+4*j+i,depths=o['depths'],legal=o['legal'],label=name))
  if any(n['legal']for n in nulls):rows.append(dict(model=m,label='NULL_ACCEPTS',eye_calls=0,nulls=nulls));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  name=f'EYE_{m}';assert not(R/f'{name}_STARTED.json').exists();write(R/f'{name}_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_parent_call=True));inp=dict(model=m,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp);o=solve(inp);write(G/'outputs'/f'{name}.json',o);seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')))
  row=dict(model=m,label='EYE_CANDIDATE'if o['legal']else'EYE_EMPTY',eye_calls=1,legal=o['legal'],depths=o['depths'],nulls=nulls);rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));clock('eye_model_checkpoint',model=m,label=row['label'],depths=o['depths'])
  if o['legal']:
   (R/'EYE_CANDIDATE.md').write_text('# Legal Eye candidate\n\n'+json.dumps(o['candidates'],indent=2)+'\n\nPlain reading verdict pending literal inspection; independent decryption and all1027-character reencryption passed.\n');return
  for i in range(16):
   name=f'DEPTH_{m}_{i}';nn,cert=null904(ct,966910000+100*j+i);assert nn is not None;certcheck(ct,nn,cert);write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=nn));z=solve(dict(model=m,ciphertext=nn));write(G/'outputs'/f'{name}.json',z);seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')));nulls.append(dict(seed=966910000+100*j+i,depths=z['depths'],legal=z['legal'],label=name));certs.append(dict(label=name,certificate=cert))
  D=np.array([n['depths']for n in nulls]);mx=D.max(axis=0).tolist();depths.append(dict(model=m,eye_depths=o['depths'],null_max=mx,null95=np.percentile(D,95,axis=0).tolist(),above_all_null_bodies=[b for b in range(9)if o['depths'][b]>mx[b]],upper_tail=[(1+int(sum(D[:,b]>=o['depths'][b])))/21 for b in range(9)],nulls=nulls,report_only=True));write(R/'DEPTH_RESULTS.json',dict(rows=depths));write(R/'DEPTH_NULL_CERTIFICATES.json',dict(rows=certs));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals))
 clock('stage1_checkpoint',eye_calls=sum(r['eye_calls']for r in rows))

if __name__=='__main__':
 t=time.monotonic();before=used();cmd=sys.argv[1];clock(cmd+'_before')
 try:
  if cmd in ['PILOT','GATE']:phase(cmd)
  else:globals()[cmd]()
 finally:charge(cmd+'_unmetered_overhead',max(0,time.monotonic()-t-(used()-before)))
