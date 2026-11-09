"""Owned closeout, preservation, compact bulk manifests and Git publication."""
from s3c1230_common import *
import importlib.metadata,platform

def close():
 clock('closeout',False);pres=[]
 for row in read(R/'PINS1230.json')['pins']:
  current=pin(ROOT/row['path']);assert current['sha256']==row['sha256']and current['bytes']==row['bytes'],row['path'];pres.append(dict(path=row['path'],sha256=row['sha256']))
 dump('PRESERVATION1230',dict(utc=utc(),status='PASS',pins=pres,Eye_and_parent_raw_not_rehashed=True,other_clone_read_only='Pinnedck1225tieprovenanceonly; SHAcheckedwhen copied.',protected_shared_files_not_edited=True))
 versions={}
 for n in ['numpy','scipy','ortools','z3-solver','python-sat']:
  try:versions[n]=importlib.metadata.version(n)
  except importlib.metadata.PackageNotFoundError:versions[n]='distributionmetadataunavailable; notrequiredbytheexecutedsolver'
 dump('DEPENDENCIES1230',dict(utc=utc(),python=sys.version,platform=platform.platform(),packages=versions,threads={k:os.environ[k]for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']},new_package_installs=0))
 child=G/'logs/CHILDREN1230.jsonl';events=[json.loads(l)for l in child.read_text().splitlines()]if child.exists()else[];launched=[e for e in events if e['action']=='launch'];reaped=[e for e in events if e['action']=='reaped'];missing=collections.Counter(e['pid']for e in launched)-collections.Counter(e['pid']for e in reaped);assert not missing,missing
 dump('PROCESS_AUDIT1230',dict(utc=utc(),status='PASS',tracked_launches=len(launched),tracked_reaps=len(reaped),unreaped_tracked_children=dict(missing),max_numerical_workers=2,scope='Trackedownedsolverchildren only. Directtoolhelpers completed at their recorded session boundaries; no process inventory or unrelated intervention.'))
 # Freeze append-only operational streams at this closeout boundary. Later
 # checkpoint-clock lines are bookkeeping, not unsealed solver activity.
 streams=[]
 for p in (G/'logs').glob('*.jsonl'):
  q=G/'pins'/('closeout_'+p.name);q.write_bytes(p.read_bytes());lines=q.read_bytes().splitlines(keepends=True);chunks=[];buf=bytearray()
  for line in lines:
   if buf and len(buf)+len(line)>450000:chunks.append(bytes(buf));buf=bytearray()
   buf.extend(line)
  if buf:chunks.append(bytes(buf))
  pp=[]
  for j,data in enumerate(chunks):
   dest=R/(p.stem+'_COMPLETE_PART'+str(j).zfill(3)+'.jsonl');dest.write_bytes(data);pp.append(pin(dest))
  streams.append(dict(snapshot=pin(q),records=len(lines),parts=pp))
 dump('EVENT_INDEX1230',dict(utc=utc(),streams=streams,lossless=True))
 frozen_input_hashes={}
 for p in R.glob('SEAL_*.json'):
  z=read(p)
  if isinstance(z.get('input'),dict):frozen_input_hashes[z['input']['path']]=z['input']
 entries=[];excluded=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.name=='.gitignore':continue
  rel=p.relative_to(G)
  if rel.parts[0]=='tmp'or (rel.parts[0]=='logs'and p.suffix=='.jsonl')or p.name in ['progress.json','closeout.log']:
   excluded.append(str(p.relative_to(ROOT)));continue
  name=str(p.relative_to(ROOT))
  if name in frozen_input_hashes:
   assert name in frozen_input_hashes,('No frozeninputhash',name);entry=frozen_input_hashes[name];assert p.stat().st_size==entry['bytes'];entries.append(entry|dict(hash_reused_from_frozen_call_seal=True))
  else:
   assert not(rel.parts[0]=='inputs'and('Eye'in p.name or'parent'in p.name or'bound_batch'in p.name)),('Missing frozenactualinput seal',name)
   entries.append(pin(p))
 parts=[];chunk=[];size=0
 for e in entries:
  n=len(json.dumps(e))+5
  if chunk and size+n>450000:
   name='GENERATED_MANIFEST1230_PART'+str(len(parts)).zfill(3);dump(name,dict(entries=chunk));parts.append(pin(R/(name+'.json')))
   if len(parts)%4==0:checkpoint('closeout bulk manifest parts '+str(len(parts)-3)+' to '+str(len(parts)))
   chunk=[];size=0
  chunk.append(e);size+=n
 if chunk:
  name='GENERATED_MANIFEST1230_PART'+str(len(parts)).zfill(3);dump(name,dict(entries=chunk));parts.append(pin(R/(name+'.json')))
 dump('GENERATED_MANIFEST1230',dict(utc=utc(),files=len(entries),total_bytes=sum(x['bytes']for x in entries),parts=parts,excluded_mutable_operational_paths=excluded,rule='Scientificbulk pinned; completed call inputs/outputs immutable. Rawactualinputhashes reused from ownfrozen-call seals ratherthan rereadingactualinput. Hotoperationalstreams have losslesscloseoutsnapshots.',regeneration='Restore exactpinnedpublicsourcebodies, then python scripts/s3c1230_replay_inputs.py; numericalactualcalls are not rerun without freshowner direction. Seeds/models/settings and freeze commits are in taskreceipts.'))
 if not(R/'REQUEST_DRAFT_1230.json').exists():dump('REQUEST_DRAFT_1230',dict(utc=utc(),status='UNSUBMITTED',requests=[],owner='lane3 jobline; no jobsubmitted'))
 req=read(R/'REQUEST_DRAFT_1230.json')
 if (R/'RELEASE_MAIN1230.json').exists():
  m=read(R/'RELEASE_MAIN1230.json')
  if m.get('unrun_validation',0):req['requests'].append(dict(stage='RELEASE_MAIN_VALIDATION_REMAINDER',calls=m['unrun_validation'],cap_seconds=60,cases_receipt=pin(R/'RELEASE_MAIN1230.json'),selection='caseswithstatusUNRUN_TIME_LIMIT',status='UNSUBMITTED',qualification='Same90minstage exhausted; anyextensionrequiresnewdirection. Alreadygradedpartialcaseoutputs are not retroactivelyregraded.'))
 if (R/'LITERAL_GATE1230.json').exists():
  g=read(R/'LITERAL_GATE1230.json');missing=[]
  for j,x in enumerate(g['plants']):
   if x['status']=='UNRUN_TIME_LIMIT':missing.append('literalgate_'+str(j))
  for j,x in enumerate(g['nulls']):
   if x=='UNRUN_TIME_LIMIT':missing.append('literalgate_'+str(j)+'_null')
  if missing:req['requests'].append(dict(stage='LITERAL_GATE_REMAINDER',calls=missing,cap_seconds=g['cap'],status='UNSUBMITTED',qualification='OriginalpartialgateFAILpreserved; answersexposedafterplaceholderseals. A futureownergatemustusefreshplants/nulls and anewfreeze; theseunfinishedcalls arediagnostic only. EyeRremainsineligibleuntila newgatepasses.'))
 if (R/'LITERAL_FULLGATE1230.json').exists():
  g=read(R/'LITERAL_FULLGATE1230.json');missing=[]
  for j,x in enumerate(g['plants']):
   if x['status']=='UNRUN_TIME_LIMIT':missing.append('literal_fullgate_'+str(j))
  for j,x in enumerate(g['nulls']):
   if x['status']=='UNRUN_TIME_LIMIT':missing.append('literal_fullgate_'+str(j)+'_null')
  if missing:req['requests'].append(dict(stage='LITERAL_FULL1800_GATE_REMAINDER',calls=missing,cap_seconds=1800,status='UNSUBMITTED',qualification='PartialgateFAILunchanged. Futuregatecredit requiresfreshcases underanewfreeze; theseanswer-exposedunfinishedcalls canonlybe diagnostic. NoEyeauthorizationfroma partialgate.'))
 dump('REQUEST_DRAFT_1230',req)
 (ROOT/'notes/REQUEST_DRAFT_1230.md').write_text('# REQUEST_DRAFT_1230 — unsubmitted\n\nLane 3 owns job submission. No job was submitted.\n\n```json\n'+json.dumps(req,indent=2,sort_keys=True)+'\n```\n')
 from s3c1230_report import report
 report(True);dump('FINAL1230',dict(utc=utc(),elapsed=clock('final_receipt'),root_counts=read(R/'STAGE1_1230.json')['counts'],certified_orientations=4896,readable_Eye=False,free_bytes=shutil.disk_usage(ROOT).free,owner_gate='98%plusprovenequivalenceunchanged',no_job_submission=True));checkpoint('final report source replay preservation artifact manifest and unsubmitted requests')
if __name__=='__main__':close()
