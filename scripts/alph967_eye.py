"""New step967 one-shot runner; no historical Eye runner is invoked."""
from alph967_common import *
from alph967_search import solve
from alph967_independent import compare
from alph967_nulls import null904
from alph967_nullcheck import certcheck
def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph967_*'))if p.is_file()}
def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),('FREEZE_NOT_PUSHED',p.name)
def freeze():
 clock('stage3_before_freeze');passes=[r for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES'];pins=read(R/'PINS.json')
 doc=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_eye_access=True,cells=passes,runner='scripts/alph967_eye.py execute',runtime_files=files(),binary_sha256=sha(G/'census967.dylib'),null_binary_sha256=sha(G/'null967.dylib'),gate_results_sha256=sha(R/'GATE_RESULTS.json'),packet_sha256=pins['packet_sha256'],historical_cache_path=pins['packet_path'],fallback='Historical933 framed cache is absent in this clone (metadata check only). After this protocol is committed AND pushed, read data/derived/messages.json once, authenticate raw SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08, select east1 west1 east2 west2 east3 west3 east4 west4 east5, values[1:], write owned EYE_INPUT.json with original933 serialization, require exact framed SHA92163ee3 and validate all lengths/forks/range83/no-doubles. Any failure is FAILED_CONTROL and stop.',caps=dict(seconds_per_call=60,keys=10000,domain_per_cell=6806,numerical_workers=1),nulls=dict(count=4,seed='967900000+4*j+i; j in this exact pass order, i0..3',builder='Pinned unchanged958/963 904/759 detector-only parent law; no synthetic source pairs or rerolls',before_eye='Every null certified and exhaustive zero legal keys before the one parent call for that cell; a legal control withholds its parent.'),solver='Identical legality-only gate solver/key order/caps. Full-domain per-body maximum physical prefix, independently reset bodies, including canonical syntax; not joint-search traces. Independent audit uses vectorized inverse arithmetic, separate inverse charts and regex physical reencryption. Exactly one recovery call per cell; independent recount audits that sealed census and supplies no refit.',prior='All-nine historical lengths, openings and prior empty/depth results informed the task. No held-out Eye independence or universal family exclusion claim.',depth='Four fresh control nulls only, descriptive min/max and Eye placement. W3 is body5 (west3). No post-depth follow-up or fitting.',candidate='Any full legal Eye key => EYE_CANDIDATE/Tier2, quote every full body and independent reencryption, then stop all remaining scientific work.',packet_control='Only authentication/framing is checked at input time; no machine is selected by Eye contents.',budgets=dict(awake_seconds=12600,machine_seconds=7200,stage3_seconds=3000))
 write(R/'EYE_FREEZE967.json',doc);(R/'EYE_RUN967.md').write_text('# Step967 frozen Eye run\n\n'+json.dumps(doc,ensure_ascii=False,indent=2)+'\n');clock('stage3_freeze_checkpoint',passes=len(passes))
def load_eye(fr):
 assert not(R/'EYE_ACCESS.json').exists(),'NO_SECOND_PACKET_ACCESS'
 cached=ROOT/fr['historical_cache_path'];out=G/'EYE_INPUT.json'
 if cached.exists():
  raw=cached.read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['packet_sha256'];out.write_bytes(raw);raw_reads=0
 else:
  write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_pushed=True,raw_read_allowance=1))
  raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08','FAILED_CONTROL_RAW_PACKET'
  data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];write(out,dict(ciphertext=ct));raw_reads=1
 assert sha(out)==fr['packet_sha256'],'FAILED_CONTROL_FRAMED_PACKET'
 ct=read(out)['ciphertext'];validate_framing(ct);assert all(type(x)is int and 0<=x<83 for x in flatten(ct));assert len(set(flatten(ct)))==83;assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
 write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_pushed=True,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),raw_reads=raw_reads,framed_sha256=sha(out),framed_bytes=out.stat().st_size,lengths=L,opening_forks=36,labels=83,no_doubles=True))
 return ct
def execute():
 clock('stage3_before_access');pushed(R/'EYE_RUN967.md');pushed(R/'EYE_FREEZE967.json');fr=read(R/'EYE_FREEZE967.json')
 for p,h in fr['runtime_files'].items():assert sha(ROOT/p)==h,('RUNTIME_CHANGED',p)
 assert sha(G/'census967.dylib')==fr['binary_sha256']and sha(G/'null967.dylib')==fr['null_binary_sha256'];ct=load_eye(fr);rows=[];certs=[];audits=[];seals=[]
 for j,cell in enumerate(fr['cells']):
  name=cell['cell'];nulls=[]
  for i in range(4):
   seed=967900000+4*j+i;null,cert=null904(ct,seed);assert null is not None,cert;spans=certcheck(ct,null,cert);certs.append(dict(cell=name,index=i,certificate=cert,independent_spans=spans));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs))
   label=f'EYE_{name}_N{i}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=null);write(G/'inputs'/f'{label}.json',inp);path=G/'outputs'/f'{label}.json';assert not path.exists();out=solve(inp);write(path,out);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)));audit=compare(inp,out);audits.append(dict(input_label=label,**audit));assert out['status']=='EXHAUSTIVE';nulls.append(dict(seed=seed,legal=out['legal'],depths=out['depths'],certificate_sha256=digest(cert)))
  if any(n['legal']for n in nulls):rows.append(dict(cell=name,label='NULL_ACCEPTS',eye_calls=0,nulls=nulls));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  label=f'EYE_{name}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=ct);write(G/'inputs'/f'{label}.json',inp);path=G/'outputs'/f'{label}.json';assert not path.exists();write(R/f'EYE_STARTED_{name}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_call=True,all_four_control_nulls_empty=True));out=solve(inp);write(path,out);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));audit=compare(inp,out);audits.append(dict(input_label=label,**audit));mn=[min(n['depths'][b]for n in nulls)for b in range(9)];mx=[max(n['depths'][b]for n in nulls)for b in range(9)]
  row=dict(cell=name,model=cell['model'],alphabet=cell['alphabet'],label='EYE_CANDIDATE'if out['legal']else'EYE_EMPTY',eye_calls=1,legal=out['legal'],depths=out['depths'],null_min=mn,null_max=mx,above_all_null_bodies=[b for b in range(9)if out['depths'][b]>mx[b]],W3=dict(body=5,eye=out['depths'][5],null_max=mx[5],above_all_null=out['depths'][5]>mx[5]),nulls=nulls,audit=audit)
  rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/'EYE_RECOUNTS.json',dict(rows=audits));write(R/'DEPTH.json',dict(rows=[{k:v for k,v in r.items()if k not in('audit','nulls')}for r in rows],report_only=True,W3_body_index=5));clock('eye_cell_checkpoint',cell=name,label=row['label'])
  if out['legal']:
   report=['# EYE_CANDIDATE — Tier 2',name,'All complete texts below independently re-encrypt. Reading/hand segmentation requires immediate Tier2 review.']
   for c in out['candidates']:report+=['Key '+str(c['key'])]+[f'Body{b}: '+s for b,s in enumerate(c['plaintext'])]
   (R/'EYE_CANDIDATE.md').write_text('\n\n'.join(report)+'\n');write(R/'CANDIDATE_STOP.json',dict(cell=name,tier=2,stop_remaining_stages=True));return
 write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));clock('stage3_eye_checkpoint',calls=sum(r['eye_calls']for r in rows))
if __name__=='__main__':stage(sys.argv[1],globals()[sys.argv[1]])
