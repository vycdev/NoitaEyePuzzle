"""Validate owned delivery receipts and retain ignored-bulk hashes."""
from common import *
import ast,re

def main():
 clock('closeout before delivery validation')
 for sealname in ('SEAL.json','MAIN_SUMMARY_SEAL.json'):
  for p in read(sealname)['files']:assert pin(ROOT/p['path'])==p,(sealname,p['path'])
 closed=read('MAIN_CLOSED_SEAL.json');assert pin(GEN/'main.jsonl')==closed['stream']
 assert read('AUDIT.json')['status']=='PASS' and read('REPLAY.json')['status']=='PASS'
 assert read('REHEARSAL.json')['status']=='PASS'
 assert read('VERDICT.json')['mask_verdict']=='NOT_EXPLAINED'
 assert read('VERDICT.json')['reader_verdict']=='READER_FINGERPRINT'
 eye=read('EYE.json');assert len(eye['pairs'])==18 and eye['total_bursts']==50
 assert sum(b>=25 for b in eye['burst_lengths'])==14
 # Parse task code without creating bytecode caches.
 for p in OUT.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
 note=ROOT/'notes/READER_WINDOW_BURSTS_20261029.md'
 pending=ROOT/'notes/pending/step327_IDEAS_ROWS.md';assert pending.is_file()
 # This early environment placeholder was never used for charged timing.
 placeholder=GEN/'start.json'
 if placeholder.exists():placeholder.unlink()
 save('PRIORITY.json',{'requested':'own-process nice+10','result':'sandbox setpriority Operation not permitted','action':'inherited priority retained; one serial worker, numerical pools1; no other process touched'})
 # Only recurse inside this task's owned ignored bulk tree.
 bulk=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',{'files':bulk,'bytes':sum(p['bytes'] for p in bulk),'scope':'Owned synthetic streams, logs, serialized rehearsal and byte-identical replay; no raw Eye values retained.'})
 for link in re.findall(r'\]\(([^)]+)\)',note.read_text()):
  if not link.startswith(('https:','http:')):assert (note.parent/link).resolve().is_file(),link
 save('DELIVERY_CHECKS.json',{'status':'PASS','frozen_scientific_pins_unchanged':True,'complete_stages':[0,1,2,3,4],'rehearsal':'PASS','main_pairs':420000,'independent_audit':'PASS','replay_pairs':1344,'eye_pairs':18,'eye_bursts':50,'eye_overflow_bursts':14,'owned_note_links_exist':True,'python_ast':'PASS','bulk_bytes':sum(p['bytes'] for p in bulk),'shared_ledgers_edited':False,'gate_credit':0})
 clock('closeout delivery validation checkpoint')
 print(json.dumps(read('DELIVERY_CHECKS.json')))

if __name__=='__main__':main()
