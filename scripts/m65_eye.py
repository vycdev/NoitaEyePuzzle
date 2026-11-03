"""Two committed releases: protocol before packet access, certificates before search."""
from m65_campaign import *
import numpy as np

def pushed(path):
 rel=str(path.relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==path.read_bytes(),('FREEZE_NOT_PUSHED',rel)
def eligible():return[r['model']for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES']
def freeze():
 clock('stage4_before_protocol_freeze');models=eligible();doc=dict(models=models,files=files(),binary_sha256=sha(G/'census963.dylib'),null_binary_sha256=sha(G/'null956.dylib'),gate_results_sha256=sha(R/'GATE_RESULTS.json'),domain={m:domain(m)for m in models},packet_path=read(R/'PINS.json')['packet_path'],packet_sha256=read(R/'PINS.json')['packet_sha256'],packet_access='Only after EYE_RUN963_M65.md protocol is committed and pushed. Read existing authenticated933 framed cache; no raw read unless it is missing. Restore from frozen933 adapter only if cache missing, otherwise stop for a separate precise source blocker.',nulls=dict(count=4,seed='963900000+4*j+i; j in frozen model order, i0..3',builder='Unchanged904/759 detector-only Eye-parent law, no extra synthetic pairs or rerolls.',certification='All control nulls built and independently certified before any Eye search; certificate hashes added to EYE_RUN963_M65.md and pushed as a second release before the first search.'),depth=dict(count=20,fresh_report_nulls=16,control_nulls=4,seed='963800000+100*j+i; j in frozen model order,i0..15',statistic='Unchanged DEPTH955: exact maximum legal extendible physical prefix per independently reset body over WHOLE paid finite key domain. No joint-search warmup traces.',placement='Report each Eye body against all20 Eye-parent nulls (16 fresh report-only plus4 certified controls): min,max,95th percentile linear/type7,strictly above every null and add-one upper-tail rank(1+#null>=Eye)/21. All descriptive; no family-depth revival, tuning or promotion.'),solver='Exactly frozen gate full-domain solver,900s call+900s independently recounted,10000-key capacity fails. Same A27v3 reported but ANY complete legal Eye key means EYE_CANDIDATE regardless of language score.',run='Exactly one Eye call per gate-pass, only after four certified control-null calls with zero legal keys. Any control null key =>NULL_ACCEPTS and withhold that machine Eye. No retry/refit. Any Eye legal key =>quote full decryption, EYE_CANDIDATE, stop all new searches.',prior='All-nine published framing and earlier all-nine Eye empties/depths informed the family choice. These are finite literal-key tests, not independent confirmation or universal exclusion.',sequential_release_reason='The prompt forbids packet access before a pushed EYE_RUN963_M65.md, while requesting packet-derived certificates in that document. First push commits the full unchanged protocol; second push binds all actual certificates before searching. No parent content is needed for the first release.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_m65_eye_access=True)
 write(R/'EYE_FREEZE.json',doc);(R/'EYE_RUN963_M65.md').write_text('# Marathon65 Eye run963 protocol\n\n'+json.dumps(doc,indent=2)+'\n\nCertificate release pending: no packet access or search has occurred.\n');clock('stage4_protocol_checkpoint',models=models)
def prepare():
 clock('stage4_before_packet_access');pushed(R/'EYE_RUN963_M65.md');pushed(R/'EYE_FREEZE.json');fr=read(R/'EYE_FREEZE.json')
 for path,h in fr['files'].items():assert sha(ROOT/path)==h
 assert sha(G/'census963.dylib')==fr['binary_sha256']and sha(G/'null956.dylib')==fr['null_binary_sha256'];assert not(R/'EYE_ACCESS.json').exists()
 path=ROOT/fr['packet_path'];assert path.exists(),('AUTHENTICATED_CACHE_MISSING',str(path),'No raw fallback performed by this runner; build pinned933 adapter if missing.')
 data=path.read_bytes();assert hashlib.sha256(data).hexdigest()==fr['packet_sha256'];ct=json.loads(data)['ciphertext'];validate_framing(ct);write(G/'inputs/EYE_PARENT.json',dict(ciphertext=ct));write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_pushed=True,protocol_commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),packet_sha256=hashlib.sha256(data).hexdigest(),raw_reads=0,authenticated_cached_packet=True))
 certs=[]
 for j,m in enumerate(fr['models']):
  for i in range(4):
   seed=963900000+4*j+i;null,cert=null904(ct,seed);assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert);spans=certcheck(ct,null,cert);name=f'EYE_{m}_CONTROL{i}';write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=null));certs.append(dict(model=m,label=name,certificate=cert,independent_spans=spans))
 write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs,before_any_search=True));certdoc=dict(certificate_file='EYE_NULL_CERTIFICATES.json',sha256=sha(R/'EYE_NULL_CERTIFICATES.json'),rows=[dict(model=r['model'],label=r['label'],seed=r['certificate']['seed'],null_sha256=r['certificate']['null_sha256'],changed=sum(x['changed']for x in r['certificate']['rows']),independent_spans=r['independent_spans'])for r in certs],before_any_search=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'EYE_CERTIFICATE_RELEASE.json',certdoc);(R/'EYE_RUN963_M65.md').write_text('# Marathon65 Eye run963 frozen protocol and certified nulls\n\n'+json.dumps(fr,indent=2)+'\n\n## Certified Eye-parent control nulls\n\n'+json.dumps(certdoc,indent=2)+'\n');clock('stage4_null_certificate_checkpoint',nulls=len(certs))
def run():
 clock('stage4_before_search');pushed(R/'EYE_RUN963_M65.md');pushed(R/'EYE_NULL_CERTIFICATES.json');pushed(R/'EYE_CERTIFICATE_RELEASE.json');fr=read(R/'EYE_FREEZE.json')
 for path,h in fr['files'].items():assert sha(ROOT/path)==h
 ct=read(G/'inputs/EYE_PARENT.json')['ciphertext'];rows=[];audits=[];seals=[]
 for j,m in enumerate(fr['models']):
  nulls=[]
  for i in range(4):
   name=f'EYE_{m}_CONTROL{i}';inp=read(G/'inputs'/f'{name}.json');path=G/'outputs'/f'{name}.json';assert not path.exists();o=solve(inp);write(path,o);audit=compare(inp,o);audits.append(dict(input_label=name,**audit));seals.append(dict(label=name,sha256=sha(path)));nulls.append(dict(seed=963900000+4*j+i,legal=o['legal'],admitted=len(o['accepted_indices']),depths=o['depths']))
  if any(n['legal']for n in nulls):rows.append(dict(model=m,label='NULL_ACCEPTS',eye_calls=0,nulls=nulls));continue
  name=f'EYE_{m}';inp=dict(model=m,ciphertext=ct);path=G/'outputs'/f'{name}.json';assert not path.exists();write(G/'inputs'/f'{name}.json',inp);write(R/f'EYE_{m}_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_call=True,certificate_release_pushed=True,commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()));o=solve(inp);write(path,o);seals.append(dict(label=name,sha256=sha(path)));audit=compare(inp,o);audits.append(dict(input_label=name,**audit));row=dict(model=m,label='EYE_CANDIDATE'if o['legal']else'EYE_EMPTY',eye_calls=1,legal=o['legal'],admitted=len(o['accepted_indices']),depths=o['depths'],nulls=nulls,audit=audit);rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/'EYE_RECOUNTS.json',dict(rows=audits));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));clock('eye_model_checkpoint',model=m,label=row['label'])
  if o['legal']:
   report=['# EYE_CANDIDATE '+m,'Any legal key triggers this label. No independent readability judgement.']
   for c in o['candidates']:report+=['Key '+str(c['key'])]+[f'Body{b}: '+s for b,s in enumerate(c['plaintext'])]
   (R/'EYE_CANDIDATE.md').write_text('\n\n'.join(report)+'\n');write(R/'CANDIDATE_STOP.json',dict(model=m,stop_new_work=True));return
 write(R/'EYE_RESULTS.json',dict(rows=rows));clock('stage4_eye_checkpoint',eye_calls=sum(r['eye_calls']for r in rows))
def depths():
 assert not(R/'CANDIDATE_STOP.json').exists();clock('depth_before');fr=read(R/'EYE_FREEZE.json');ct=read(G/'inputs/EYE_PARENT.json')['ciphertext'];eye={r['model']:r for r in read(R/'EYE_RESULTS.json')['rows']};rows=[];certs=[];audits=[];seals=[]
 for j,m in enumerate(fr['models']):
  if eye[m]['label']!='EYE_EMPTY':continue
  nulls=[];modelcerts=[]
  for i in range(16):
   name=f'DEPTH_{m}_N{i}';seed=963800000+100*j+i;null,cert=null904(ct,seed);assert null is not None,('NULL_BUILD_BLOCKED',name,cert);spans=certcheck(ct,null,cert);modelcerts.append(dict(label=name,model=m,certificate=cert,independent_spans=spans));inp=dict(model=m,ciphertext=null);write(G/'inputs'/f'{name}.json',inp);path=G/'outputs'/f'{name}.json';assert not path.exists();o=solve(inp);write(path,o);audit=compare(inp,o);audits.append(dict(input_label=name,**audit));seals.append(dict(label=name,sha256=sha(path)));nulls.append(dict(seed=seed,depths=o['depths'],legal=o['legal'],admitted=len(o['accepted_indices'])))
   if i%8==7:clock('depth_batch_checkpoint',model=m,completed=i+1)
  certpath=R/f'DEPTH_{m}_NULL_CERTIFICATES.json';write(certpath,dict(rows=modelcerts));certs.append(dict(model=m,path=certpath.name,sha256=sha(certpath),count=len(modelcerts)))
  E=eye[m]['depths'];comparison=nulls+eye[m]['nulls'];D=np.array([n['depths']for n in comparison]);mx=D.max(axis=0).tolist();mn=D.min(axis=0).tolist();q=np.percentile(D,95,axis=0,method='linear').tolist();above=[i for i in range(9)if E[i]>mx[i]];rows.append(dict(model=m,eye_depths=E,null_min=mn,null_max=mx,null95=q,above_every_null_bodies=above,add_one_upper_tail=[(1+sum(n['depths'][b]>=E[b]for n in comparison))/21 for b in range(9)],nulls=comparison,report_only=True));write(R/'DEPTH_RESULTS.json',dict(rows=rows));write(R/'DEPTH_NULL_CERTIFICATES.json',dict(rows=certs));write(R/'DEPTH_RECOUNTS.json',dict(rows=audits));write(R/'DEPTH_OUTPUT_SEAL.json',dict(rows=seals));clock('depth_model_checkpoint',model=m,above_every_null_bodies=above)
 clock('stage4_checkpoint')
if __name__=='__main__':
 t=time.monotonic();before=used()
 try:globals()[sys.argv[1]]()
 finally:charge('eye_'+sys.argv[1]+'_overhead',max(0,time.monotonic()-t-(used()-before)))
