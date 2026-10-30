"""Read sealed outputs and independently replay the finished science product."""
import hashlib,json,os
from pathlib import Path
import pipeline418 as p
import campaign418 as c
from finalizer418 import finalize,PLANTS,NULLS
R=p.R

def main():
 manifest=json.loads((R/'GENERATED_MANIFEST.json').read_text());total=0
 for name,meta in manifest['files'].items():
  path=R/name;size=path.stat().st_size;assert size==meta['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256'],name;total+=size
 assert total==manifest['total_bytes'] and len(manifest['files'])==manifest['file_count']
 c.check_pins();status=json.loads((R/'FINAL_STATUS.json').read_text())
 for n,k in [('SCIENCE418.json','science_sha256'),('SCIENCE418.txt','prose_sha256')]:assert c.hash_file(n)==status[k]
 science=json.loads((R/'SCIENCE418.json').read_text());assert status['verdict']==science['verdict'] and (R/'SCIENCE418.txt').read_text()==p.text_report(science)
 # This new audit uses a distinct access log and an initially empty rebuild directory.
 suffix=os.environ.get('STEP418_AUDIT_SUFFIX','')
 if suffix and not suffix.isalnum():raise ValueError('audit suffix must be alphanumeric')
 auditlog=R/f'generated/audit_access{suffix}.jsonl'
 assert not auditlog.exists()
 def log(event,path):
  with auditlog.open('a') as f:f.write(json.dumps({'event':event,'path':str(path.relative_to(R)),'sha256':p.digest(path)},sort_keys=True)+'\n')
 p.log=log
 c.read=p.read
 namespace='audit_rebuild'+suffix;(R/'generated'/namespace).mkdir(exist_ok=False)
 counts={}
 for name,plants,nulls in [('pilot',[418010000],[418011000]),('main',PLANTS,NULLS)]:
  p.verify_seal(name+'_inputs');p.verify_seal(name+'_outputs')
  stems=[f'{name}{t}' for t in plants+nulls]
  for t in plants:p.regenerate(t,namespace)
  for t,parent in zip(nulls,plants):
   packet=p.null(p.read(p.packet_path(parent),'audit_null_parent'),t)
   assert packet==p.read(p.packet_path(t),'audit_null')
   p.save(f'generated/{namespace}/null{t}.json',packet)
  reps=0
  for tag,stem in zip(plants+nulls,stems):
   packet=p.read(p.packet_path(tag),'audit_input');out=p.read(p.output_path(stem),'audit_output')
   for rep in out.get('replicate_stems',[]):p.rebuild_native(packet,rep);reps+=1
  rows,nrows=c.score(name,plants,nulls,stems,False)
  for row,stem in zip(rows,stems):
   if row.get('certified'):
    cert=p.read(f'generated/certificates/{stem}.json','audit_certificate')
    assert p.replay_certificate(cert,p.read(p.packet_path(row['tag']),'audit_cert_input'),p.read(p.answer_path(row['tag']),'audit_cert_answer'),p.read(p.output_path(stem),'audit_cert_output'))==row['certificate_sha256']
  if name=='main':
   reconstructed=finalize(rows,nrows);assert p.canonical(reconstructed)==p.canonical(science) and p.text_report(reconstructed)==(R/'SCIENCE418.txt').read_text()
  else:
   assert p.canonical({'plants':rows,'nulls':nrows})==p.canonical(p.read('generated/pilot_science.json','audit_pilot_science'))
  counts[name]={'plants':len(plants),'nulls':len(nulls),'native_replicates':reps,'certificates':sum(r.get('certified',False) for r in rows)}
 c.check_pins()
 p.save('AUDIT418.json',{'status':'PASS','manifest_files_verified':len(manifest['files']),'manifest_bytes_verified':total,'sets':counts,'output_seals':True,'science_and_prose_equal':True,'no_new_search':True,'checkpoint':p.clock('independent_audit_complete')})
 c.inventory()
 print(json.dumps({'status':'PASS','sets':counts,'manifest_files_verified':len(manifest['files']),'bytes':total}),flush=True)
if __name__=='__main__':main()
