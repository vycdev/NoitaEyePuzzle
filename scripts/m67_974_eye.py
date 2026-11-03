"""One conditional Eye census per gate pass; pushed contract mandatory."""
from m67_974_common import *
import m67_974_models as M
from m67_974_campaign import pins,solve,certify,draft
from m67_974_nulls import null904
from m67_974_depth import batch

def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),('PUSH_REQUIRED',str(p))
def freeze():
 clock('stage5_freeze_before');pins();gates=read(R/'GATES.json');pilot={r['machine']:r for r in read(R/'PILOT.json')['rows']};models=[r['machine']for r in gates['rows']if r['label']=='GATE_PASSES'];models.sort(key=lambda m:pilot[m]['forecast_seconds']);p=read(R/'PINS.json');candidates=[ROOT/p['packet_path'],Path('/Users/vycdev/code/NoitaEyePuzzle')/p['packet_path']];packet=next((x for x in candidates if x.is_file()),None);assert packet is not None,'EXTERNAL_BLOCKER: frozen public933packet missing from task andlane1clones'
 assert models,'NO_GATE_PASS'
 files=['scripts/m67_974_eye.py','scripts/m67_974_campaign.py','scripts/m67_974_depth.py','scripts/m67_974_depth.cpp','scripts/m67_974_independent.py']
 quality=['ENGINE_CHECK.json','DEPTH_CONTROL.json','RECOUNT_CONTROL.json','DEPTH_RECOUNT_CONTROL.json','GEOMETRY_CONTROL.json','PRE_GATE_AUDIT.json'];fr=dict(quality_receipts={name:sha(R/name)for name in quality},models=models,order='cheapest pilotforecast first',j='index in this frozen model order',engine_sha256=sha(R/'ENGINE_FREEZE.json'),wordlist_sha256=sha(R/'WORDLIST.txt'),gates_sha256=sha(R/'GATES.json'),pilot_sha256=sha(R/'PILOT.json'),files={p:sha(ROOT/p)for p in files},packet_path=str(packet),packet_sha256=p['packet_sha256'],joint_cap_seconds=240,controls='974900000+4j+i,i0..3; exhaustive0legal required before parent',reports='974910000+100j+i,i0..19; separate20 report-only nulls',report_depth_cap_seconds=90,report_depth_source_sha256=sha(R/'DEPTH_CONTROL.json'),report_only=True,one_joint_eye_call_per_model=True,no_new_eye_after_awake_seconds=10800,max_forecast_parent_plus4null_seconds=1500,forecasts={m:5*pilot[m]['forecast_seconds']for m in models},stop='Any legal parentkey => EYE_CANDIDATE; physical reencryption, quote every distinct full text verbatim, stop other parentcalls. No interpretation.',prior_exposure='Allnine structural facts and M66depths alreadyknown; no held-out claim. Only local finite prior membership is tested; no language ranking.',null_first=True,before_eye_packet_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'EYE_FREEZE974.json',fr);(R/'EYE_RUN974.md').write_text('# Marathon67 one-shot Eye contract\n\n'+json.dumps(fr,indent=2)+'\n');clock('stage5_freeze_checkpoint',models=models,packet_location=str(packet))
def run():
 clock('stage5_before');pins();pushed(R/'EYE_FREEZE974.json');pushed(R/'EYE_RUN974.md');fr=read(R/'EYE_FREEZE974.json');assert sha(R/'GATES.json')==fr['gates_sha256']and sha(R/'PILOT.json')==fr['pilot_sha256']
 for p,h in fr['files'].items():assert sha(ROOT/p)==h,('EYE_FROZEN_SOURCE_CHANGED',p)
 for name,h in fr['quality_receipts'].items():assert sha(R/name)==h,('EYE_CONTROL_CHANGED',name)
 assert not(R/'EYE_ACCESS974.json').exists(),'ONE_PACKET_READ'
 raw=Path(fr['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['packet_sha256'];ct=json.loads(raw)['ciphertext'];validate_framing(ct);assert set(flatten(ct))==set(range(83));write(R/'EYE_ACCESS974.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_sha256=fr['packet_sha256'],source=fr['packet_path'],one_parent_read=True));write(G/'inputs'/'EYE_PARENT.json',dict(ciphertext=ct));rows=[];depthrows=[]
 for j,m in enumerate(fr['models']):
  elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
  if elapsed>=10800 or fr['forecasts'][m]>1500:
   draft(m,'NewEye3hour cutoff or parent+4nullforecast>25minutes',fr['forecasts'][m]/5);rows.append(dict(machine=m,label='REQUEST_DRAFT',eye_calls=0));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  clock('eye_model_before',machine=m,forecast_seconds=fr['forecasts'][m]);certs=[];seals=[];controls=[]
  for i in range(4):
   seed=974900000+4*j+i;nn,c=null904(ct,seed);assert nn is not None,('NULL_BUILD_BLOCKED',m,i);ind=certify(ct,nn,c);certs.append(dict(name=f'EYE_{m}_CONTROL{i}',certificate=c,independent_certificate=ind));write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs));name=f'EYE_{m}_CONTROL{i}';write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=nn));o=solve(m,nn,seconds=fr['joint_cap_seconds']);write(G/'outputs'/f'{name}.json',o);seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')));controls.append(dict(name=name,legal=o['legal'],status=o['status']));write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals));clock('eye_control_checkpoint',machine=m,i=i,legal=o['legal'],status=o['status'])
  if any(c['legal']or c['status']!='EXHAUSTIVE'for c in controls):
   rows.append(dict(machine=m,label='EYE_NULL_BLOCKS',controls=controls,eye_calls=0));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
  if elapsed>=10800:
   draft(m,'3hournewEye cutoff aftercontrols',fr['forecasts'][m]/5);rows.append(dict(machine=m,label='REQUEST_DRAFT',controls=controls,eye_calls=0));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  marker=R/f'EYE_{m}_STARTED.json';assert not marker.exists();write(marker,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));name=f'EYE_{m}';write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=ct));o=solve(m,ct,seconds=fr['joint_cap_seconds']);write(G/'outputs'/f'{name}.json',o);seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')));write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals));label='EYE_CANDIDATE'if o['legal']else'EYE_EMPTY'if o['status']=='EXHAUSTIVE'else'EYE_UNKNOWN';rows.append(dict(machine=m,label=label,legal=o['legal'],status=o['status'],eye_calls=1,controls=controls,seconds=o['seconds']));write(R/'EYE_RESULTS.json',dict(rows=rows));clock('eye_parent_checkpoint',machine=m,label=label,legal=o['legal'])
  if o['legal']:
   seen=set();chunks=['# Tier2 EYE_CANDIDATE: '+m,'All complete keys independently reencrypt; verbatim text, no interpretation.']
   for c in o['candidates']:
    if c['text_sha256']in seen:continue
    seen.add(c['text_sha256']);chunks.append('Key '+json.dumps(c['key'])+'\n\n```text\n'+'\n'.join(c['plaintext'])+'\n```')
   (R/f'EYE_CANDIDATE_{m}.md').write_text('\n\n'.join(chunks)+'\n');return
  nulls=[]
  for i in range(20):
   seed=974910000+100*j+i;nn,c=null904(ct,seed);assert nn is not None,('REPORT_NULL_BUILD_BLOCKED',m,i);ind=certify(ct,nn,c);name=f'EYE_{m}_REPORT{i}';certs.append(dict(name=name,certificate=c,independent_certificate=ind));write(G/'inputs'/f'{name}.json',dict(machine=m,ciphertext=nn));nulls.append(nn)
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs));ds=[]
  for b in range(9):ds.append(batch(m,[ct[b]]+[n[b]for n in nulls],seconds=fr['report_depth_cap_seconds']));clock('eye_depth_body_checkpoint',machine=m,body=b,status=ds[-1]['status'])
  ed=[d['depths'][0]for d in ds];nd=[[d['depths'][i+1]for d in ds]for i in range(20)];depthrows.append(dict(machine=m,eye_depths=ed,null_depths=nd,null_max=[max(n[b]for n in nd)for b in range(9)],batches=ds,all_exact=all(d['status']=='EXHAUSTIVE'for d in ds),above_all20=[b for b in range(9)if ds[b]['status']=='EXHAUSTIVE'and ed[b]>max(n[b]for n in nd)],report_only=True));write(R/'DEPTH.json',dict(rows=depthrows));clock('eye_model_checkpoint',machine=m,label=label)
 clock('stage5_checkpoint',models=len(rows),eye_calls=sum(r['eye_calls']for r in rows))
if __name__=='__main__':stage('stage5_'+sys.argv[1],globals()[sys.argv[1]])
