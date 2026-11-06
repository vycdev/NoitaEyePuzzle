"""Pinned scientific artifacts and exact administrative book reservation audit."""
from sd1151_common import *
def main():
 clock('stage0_before')
 paths=['notes/MARATHON97_20261106.md']
 paths += ['results/marathon97_1149_20261106/'+s+'.json' for s in ('KILL_TABLE1149','STAGE_DISPOSITION1149','ENCODER_CONTROLS1149','PROPOSALS1149','RESERVATIONS1149','NUMERICAL_PINS1149')]
 paths += ['scripts/m97_1149_'+s+'.py' for s in ('models','common','source','admission','stage1')]
 paths += ['notes/MARATHON81_20261105.md','notes/PHASEDRIVE_20261106.md','notes/CHAINKEY_20261106.md','notes/MARATHON96_20261106.md','scripts/cy1135_measure.py','scripts/cy1135_metrics.cpp','scripts/rt1065_native.cpp','scripts/m96_1141_countgate.py','scripts/ud1100_screen.py','scripts/em1133_masksat.py','scripts/ct1085_stage1.py','scripts/pd1143_drive_source.py','scripts/pd1143_drive_models.py','scripts/pd1143_models.py','scripts/ck1144_models.py','scripts/ck1144_sources.py','scripts/m81_1054_model.py']
 paths += ['results/chainkey_1144_20261106/'+s+'.json' for s in ('SOURCE_CONTRACT1144','OPENINGTREE1144','KILL_TABLE1144','CHAINS1144')]
 paths += ['results/phasedrive_1143_20261106/'+s+'.json' for s in ('PROPOSALS_DRIVE1143','KILL_TABLE_AUTO_DRIVE1143','POWER_PROTOCOL_DRIVE1143')]
 pins=[]
 for p in paths:
  raw=subprocess.check_output(['git','show',PIN+':'+p],cwd=ROOT);dst=G/'pinned'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
  pins.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),current_matches=(ROOT/p).exists() and hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==hashlib.sha256(raw).hexdigest()))
 steps={1004,*range(1006,1152)};ids=set();used=set();hashes=set();covered=set();rows=[];blobs=set();clones=[]
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if key=='used_ids':used.update(int(v) for v in x if str(v).isdigit())
   if any(s in key for s in ('book','used_ids','reserved_ids','source_ids','candidate_ids','retired_used')):ids.update(int(v) for v in x if str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ('book','bid','book_id','gutenberg_id','pg_id','ebook_id'):used.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();clones.append(dict(lane=lane,head=head))
  pp=subprocess.check_output(['git','ls-files','--','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],cwd=root,text=True).splitlines()
  pp=[p for p in pp if len(Path(p).parts)==3 and not any(v in p.lower() for v in ('longjob','long_job','long-job','m69_queue_1082','/generated/','answer','truth','input','eye_')) and any(int(v) in steps for v in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p))]
  # One git archive-equivalent batch, with exact administrative path allowlist.
  for p in pp:
   raw=subprocess.check_output(['git','show',head+':'+p],cwd=root);sha=hashlib.sha256(raw).hexdigest();rows.append(dict(lane=lane,head=head,path=p,sha256=sha))
   covered.update(int(v) for v in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p) if int(v) in steps)
   if sha not in blobs:walk(json.loads(raw));blobs.add(sha)
 ids|=used;reserved=[x for x in range(72000,79000) if x not in ids][:100]
 write(G/'reservation_inventory.json',dict(records=rows,prior_hashes=sorted(hashes)))
 write(R/'RESERVATIONS1151.json',dict(required_steps=sorted(steps),covered_steps=sorted(covered|{1151}),missing_or_protected_steps=sorted(steps-covered-{1151}),records=len(rows),unique_blobs=len(blobs),clones=clones,prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserved,used_ids=[],inventory=pin(G/'reservation_inventory.json'),qualification='Committed exact administrative metadata only; missing/protected or uncommitted reservations provide no freshness assurance.',seeds=dict(pilot='1151100000+',null='1151150000+',eye_null='1151300000-3',gate='1151400000-3',gate_null='1151450000-3')))
 write(R/'PINS1151.json',dict(start_utc=START.isoformat(),pinned_commit=subprocess.check_output(['git','rev-parse',PIN],text=True).strip(),files=pins,hard_cap_seconds=12600,stage_deadlines_seconds=[900,3000,5700,7800,10200,11700,12600],packet_sha_prefix='92163ee3',Eye_imports=0,owned=['scripts/sd1151_*','results/srcdec_1151_20261106/','generated/sd1151/','notes/SRCDEC_20261106.md','notes/pending/step1151_IDEAS_ROWS.md'],disclosures=['Initial filename-only rg enumeration included results before switching to exact administrative and named scientific paths; no private/answer content opened.','python alias absent; all execution uses owner venv absolute Python.','Restart steering arrived before original deadline; original clock retained.']))
 (ROOT/'notes/SRCDEC_20261106.md').write_text('# SRCDEC — exact source-contract decision, step 1151\n\nStart 2026-11-06T22:38:33Z. Original 12,600-second conservative elapsed/awake cap retained after restart steering. Stage 0 pins Marathon97 at 732551bf4, audits committed administrative reservations across accessible lanes, and reserves fresh books. Synthetic-only; no Eye import. Owned paths and exact hashes are in PINS1151.\n')
 clock('stage0_complete',records=len(rows),unique_blobs=len(blobs),fresh_candidates=reserved[:8]);checkpoint('stage0 pinned contracts and fresh book reservations')
if __name__=='__main__':main()
