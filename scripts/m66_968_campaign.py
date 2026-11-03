"""Conditional gate and one-shot Eye coordinator; never run without prerequisites.

Synthetic pilot commands are separate. This coordinator receives no evaluator
answers during solving. Draft protocols carry no gate or Eye authorization.
"""
from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
from m66_968_source import packet
from m66_968_nulls import null904
from m66_968_verify import certcheck,provenance
from m66_968_pilot import solve,pins
from m66_968_depth_fastcheck import batch

BOOKS=[20005,20007,20008,20010]
def auxiliary():
 fr=read(R/'AUXILIARY_FINAL.json')
 for p,h in fr['files'].items():assert sha(ROOT/p)==h,(p,'AUX_SOURCE_CHANGED')
 for p,h in fr['binaries'].items():assert sha(G/p)==h,(p,'AUX_BINARY_CHANGED')

def death_class(body,d,b,witnesses):
 if d==len(body):return dict(primary='FULL_BODY',gap=None,secondary=[])
 previous=[t for t in range(d)if body[t]==body[d]];gap=d-previous[-1]if previous else None
 primary='FIRST_OCCURRENCE'if gap is None else'RETURN_GAP1'if gap==1 else'RETURN_GAP2'if gap==2 else'RETURN_GAP3_5'if gap<=5 else'RETURN_GAP6_10'if gap<=10 else'RETURN_GAP_GT10'
 tags=['SHARED_OPENING_INTERIOR'if d<OPEN[b]else'EXACT_FORK'if d==OPEN[b]else'POST_SHARED_OPENING']
 for w in witnesses:
  for bb,st in zip(w['body_pair'],w['starts']):
   if b!=bb:continue
   end=st+w['length']
   if d==st:tags.append('ISOMORPH_START')
   if d==end-1:tags.append('ISOMORPH_END')
   if st<d<end-1:tags.append('ISOMORPH_INTERIOR')
   if d in [st-1,end]:tags.append('ISOMORPH_BORDER')
 return dict(primary=primary,gap=gap,secondary=sorted(set(tags)))
def readiness():
 pilot=read(R/'PILOT.json');assert pilot['recovering']>=2,'OWNER_STOP fewer than2pilot passes'
 p=R/'CORPUS_CLEARANCE.json';assert p.exists(),'EXTERNAL_BLOCKER: step967 source history unpublished; forbidden working paths cannot supply freshness clearance'
 c=read(p);assert c['label']=='CORPUS_CLEAR'and c['gate_books']==BOOKS and c['complete_967_book_list_verified']
 for q,h in c['published_evidence'].items():
  assert q.startswith('notes/')and 'pending/'not in q,'Persist evidence in published permanent note before deletion of pending rows'
  assert sha(ROOT/q)==h
 assert not set(BOOKS)&set(c['all_excluded_books'])
 return c

def freeze_gate(m):
 clearance=readiness();pins();auxiliary();row=next(r for r in read(R/'PILOT.json')['rows']if r['machine']==m);assert row['label']=='PILOT_RECOVERS'
 doc=dict(machine=m,books=BOOKS,source_seed='968300000+100j+i',key_seed='968310000+100j+i',null_seed='968320000+100j+i',j=M.IDS.index(m),domain=DOM,seconds=600,aggregate_stage3_seconds=3600,cap_rule='smaller of600and remaining3600second phase budget minus5second closeout margin; caps never count as empty',selection='numeric lexicographic smallest complete legal key',success='>=3/4>=98% characters; independent exact reencryption of every alternative certifies residuals; unique text exact; all4nulls exhaustive0keys; cap fails',source_sha256=sha(R/'SOURCES.json'),engine_sha256=sha(R/'ENGINE_FREEZE.json'),auxiliary_sha256=sha(R/'AUXILIARY_FINAL.json'),clearance_sha256=sha(R/'CORPUS_CLEARANCE.json'),runner_sha256=sha(Path(__file__)),before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/f'GATE968_{m}.json',doc);(R/f'GATE968_{m}.md').write_text('# Frozen Marathon66 gate '+m+'\n\n'+json.dumps(doc,indent=2)+'\n')

def gate(m):
 def gate_cap():
  started=datetime.datetime.fromisoformat(read(R/'STAGE3_START.json')['utc']);remaining=3595-(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds();assert remaining>0,'Stage3time limit; remaining gate cells DEFERRED'
  return min(600,remaining)
 readiness();pins();auxiliary();fr=read(R/f'GATE968_{m}.json');assert fr['runner_sha256']==sha(Path(__file__));j=M.IDS.index(m);names=[];commits=[];certs=[]
 for i,bid in enumerate(BOOKS):
  name=f'GATE_{m}_{i}';assert not(G/'inputs'/f'{name}.json').exists(),'ONE_FRESH_COHORT_ONLY';k=M.drawkey(968310000+100*j+i);src=packet(m,bid,968300000+100*j+i);assert provenance(src)==1027;ct=M.encode(m,k,src['plaintext']);validate_framing(ct);assert M.physical_encrypt(m,k,src['plaintext'])==ct;nn,c=null904(ct,968320000+100*j+i,src['pairs']);assert nn is not None;certcheck(ct,nn,c,src['pairs'])
  write(G/'answers'/f'{name}.json',dict(key=k,source=src));commits.append(dict(name=name,answer_sha256=sha(G/'answers'/f'{name}.json')));certs.append(c)
  for suffix,ci in [('',ct),('_NULL',nn)]:
   p=G/'inputs'/f'{name+suffix}.json';write(p,dict(machine=m,ciphertext=ci));names.append(name+suffix);commits.append(dict(name=name+suffix,input_sha256=sha(p)))
 write(R/f'GATE_{m}_INPUT_COMMITMENT.json',dict(rows=commits,certificates=certs,before_search=True));seals=[]
 for name in names:
  inp=read(G/'inputs'/f'{name}.json');o=solve(m,inp['ciphertext'],seconds=gate_cap());p=G/'outputs'/f'{name}.json';assert not p.exists();write(p,o);seals.append(dict(name=name,sha256=sha(p)));clock('gate_search_checkpoint',name=name,legal=o['legal'],status=o['status'])
 write(R/f'GATE_{m}_OUTPUT_SEAL.json',dict(rows=seals,all_sealed_before_grading=True));cases=[]
 for i in range(4):
  name=f'GATE_{m}_{i}';out=read(G/'outputs'/f'{name}.json');nn=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');pt=ans['source']['plaintext'];cands=out['candidates'];selected=cands[0]if cands else None;texts={c['text_sha256']for c in cands};correct=sum(a==b for x,y in zip(pt,selected['plaintext'])for a,b in zip(x,y))if selected else 0;cert=bool(selected and all(c['independent_reencrypts']for c in cands));good=cert and correct>=math.ceil(.98*1027)and(len(texts)!=1 or correct==1027)and out['status']=='EXHAUSTIVE'
  cases.append(dict(case=i,book=BOOKS[i],legal=out['legal'],distinct_texts=len(texts),correct=correct,exact=correct==1027,qualifies=good,every_residual_certified=cert,null_legal=nn['legal'],null_status=nn['status']))
 passed=sum(c['qualifies']for c in cases)>=3 and all(c['null_legal']==0 and c['null_status']=='EXHAUSTIVE'for c in cases)
 write(R/f'GATE_{m}_RESULT.json',dict(machine=m,label='GATE_PASSES'if passed else'GATE_FAILS',cases=cases,plant_passes=sum(c['qualifies']for c in cases)));clock('gate_grade_checkpoint',machine=m,passes=sum(c['qualifies']for c in cases),label='GATE_PASSES'if passed else'GATE_FAILS')

def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),'PUSH_REQUIRED'
def eye_freeze():
 readiness();auxiliary();models=[]
 for m in M.IDS:
  p=R/f'GATE_{m}_RESULT.json'
  if p.exists()and read(p)['label']=='GATE_PASSES':models.append(m)
 assert models,'NO_EYE_AUTHORIZATION'
 fr=dict(models=models,domain=DOM,runner='scripts/m66_968_campaign.py eye_run',runner_sha256=sha(Path(__file__)),engine_sha256=sha(R/'ENGINE_FREEZE.json'),gate_pins={m:sha(R/f'GATE_{m}_RESULT.json')for m in models},packet_path=read(R/'PINS.json')['packet_path'],packet_sha256=read(R/'PINS.json')['packet_sha256'],controls='968900000+4j+i,i0..3;j in listed pass order',reports='968910000+100j+i,i0..15',joint_cap_seconds=600,stage4_cap_seconds=2400,cap_rule='Each call capped by the smaller of its stated limit and remaining2400second stage budget minus5second closeout margin; any incomplete result is UNKNOWN.',depth_batch_cap_seconds=60,depth_batch='One exact shared-prefix batch perbody over parent+20certifiednulls; cap is UNKNOWN, never empty. Reports only, no selection.',depth_source_sha256=sha(ROOT/'scripts/m66_968_depth_fast.cpp'),stop='Any parent legal key is EYE_CANDIDATE; quote all full texts and independent reencryption, promote Tier2, stop remaining searches',null_first=True,one_shot=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_eye_access=True)
 write(R/'EYE_FREEZE.json',fr);(R/'EYE_RUN968.md').write_text('# Frozen Marathon66 one-shot Eye authorization\n\n'+json.dumps(fr,indent=2)+'\n')

def eye_run():
 stage_start=time.monotonic()
 def remaining_cap(want):
  remaining=2395-(time.monotonic()-stage_start);assert remaining>0,'Stage4time limit; remaining searches not run'
  return min(want,remaining)
 readiness();pins();auxiliary();pushed(R/'EYE_RUN968.md');pushed(R/'EYE_FREEZE.json');fr=read(R/'EYE_FREEZE.json');assert fr['runner_sha256']==sha(Path(__file__));assert fr['depth_source_sha256']==sha(ROOT/'scripts/m66_968_depth_fast.cpp')
 for m,h in fr['gate_pins'].items():assert sha(R/f'GATE_{m}_RESULT.json')==h and read(R/f'GATE_{m}_RESULT.json')['label']=='GATE_PASSES'
 assert not(R/'EYE_ACCESS.json').exists(),'ONE_EYE_PACKET_READ_ONLY';raw=(ROOT/fr['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['packet_sha256'];ct=json.loads(raw)['ciphertext'];validate_framing(ct);write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_read=True,packet_sha256=fr['packet_sha256']));write(G/'inputs'/'EYE_PARENT.json',dict(ciphertext=ct));rows=[];ds=[];seals=[];certs=[]
 for j,m in enumerate(fr['models']):
  controls=[];nulls=[];ns=[]
  for i in range(4):
   seed=968900000+4*j+i;nn,c=null904(ct,seed);assert nn is not None;certcheck(ct,nn,c);certs.append(dict(machine=m,seed=seed,certificate=c));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs,before_respective_search=True));name=f'EYE_{m}_CONTROL{i}';write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=nn));o=solve(m,nn,seconds=remaining_cap(600));write(G/'outputs'/f'{name}.json',o);seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));controls.append(o);nulls.append(nn);ns.append(dict(seed=seed,name=name,legal=o['legal'],status=o['status']))
  if any(o['status']!='EXHAUSTIVE'or o['legal']for o in controls):rows.append(dict(machine=m,label='NULL_BLOCKS',eye_calls=0,controls=ns));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  marker=R/f'EYE_{m}_STARTED.json';assert not marker.exists();write(marker,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));name=f'EYE_{m}';write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=ct));out=solve(m,ct,seconds=remaining_cap(600));write(G/'outputs'/f'{name}.json',out);seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')));rows.append(dict(machine=m,label='EYE_CANDIDATE'if out['legal']else'EYE_EMPTY'if out['status']=='EXHAUSTIVE'else'EYE_UNKNOWN',eye_calls=1,legal=out['legal'],status=out['status']));write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals))
  if out['legal']:
   (R/'EYE_CANDIDATE.md').write_text('# Tier2: legal Eye candidate\n\n'+json.dumps(out['candidates'],indent=2)+'\n\nAll candidates independently reencrypt; literal reading verdict required before any further search.\n');return
  for i in range(16):
   seed=968910000+100*j+i;nn,c=null904(ct,seed);assert nn is not None;certcheck(ct,nn,c);certs.append(dict(machine=m,seed=seed,certificate=c));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs,before_respective_search=True));name=f'EYE_{m}_REPORT{i}';write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=nn));o=solve(m,nn,seconds=remaining_cap(600));write(G/'outputs'/f'{name}.json',o);seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));nulls.append(nn);ns.append(dict(seed=seed,name=name,legal=o['legal'],status=o['status']))
  depth=[batch(m,[ct[b]]+[nn[b]for nn in nulls],seconds=remaining_cap(60))for b in range(9)]
  packets=[ct]+nulls;witnesses=certs[-1]['certificate']['witnesses'];classes=[]
  for i,packet in enumerate(packets):
   for b in range(9):classes.append(dict(kind='EYE'if i==0 else'NULL',packet=i,body=b,position=depth[b]['depths'][i],exact=depth[b]['status']=='EXHAUSTIVE',**(death_class(packet[b],depth[b]['depths'][i],b,witnesses)if depth[b]['status']=='EXHAUSTIVE'else dict(primary=None,gap=None,secondary=[]))))
  ed=[d['depths'][0]for d in depth];nd=[[d['depths'][i+1]for d in depth]for i in range(20)];complete=all(d['status']=='EXHAUSTIVE'for d in depth);above=[b for b in range(9)if depth[b]['status']=='EXHAUSTIVE'and ed[b]>max(n[b]for n in nd)]
  ds.append(dict(machine=m,batch=depth,eye_depths=ed,null_depths=nd,exact=complete,above_all20=above,W3_recurs=(5 in above)if depth[5]['status']=='EXHAUSTIVE'else None,death_classes=classes,classes_sha256=sha(ROOT/'results/depth_target_966_20261103/ANATOMY_CLASSES.json'),report_only=True));write(R/'DEPTH.json',dict(rows=ds));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs));clock('eye_checkpoint',machine=m,label=rows[-1]['label'])

if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd in ['freeze_gate','gate']:stage(cmd,lambda:globals()[cmd](sys.argv[2]))
 else:stage(cmd,globals()[cmd])
