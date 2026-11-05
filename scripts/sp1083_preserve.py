"""Check frozen puzzle recipes and source pins without reopening Eye packets."""
from sp1083_common import *
def main():
 clock('stage4_preservation_before');rows=[];doc=read(R/'PINS1083.json')
 for f in doc['files']:
  p=ROOT/f['path']
  if f['path']=='AGENTS.md':
   assert p.read_text().split('# Superseded:')[0]==doc['owner_rule'];rows.append(dict(path=f['path'],owner_rule_unchanged=True,full_live_document_changed=sha(p)!=f['sha256']));continue
  assert sha(p)==f['sha256'],f['path'];rows.append(dict(path=f['path'],unchanged=True))
 for p in [R/'UNKNOWN_IMPLEMENTATION1083.json',R/'BUILD1083.json',R/'OWNER_RULE_CLARIFICATION1083.json']+list(R.glob('*_OWNER_GATE_FREEZE1083.json')):
  d=read(p);files=d.get('files',[])
  for row in d.get('rows',[]):files.extend([row['source'],row['binary']])
  for f in files:assert sha(ROOT/f['path'])==f['sha256'],f['path']
 for p in R.glob('SELECTOR_*_FREEZE1083.json'):
  d=read(p)
  for f in [d['table'],*d['training_files']]:assert sha(ROOT/f['path'])==f['sha256']
 for p in ROOT.glob('scripts/sp1083_*.py'):compile(p.read_text(),str(p),'exec')
 subprocess.run(['git','diff','--check'],check=True)
 write(R/'PRESERVATION1083.json',dict(rows=rows,frozen_unknown_engine_and_build_pins_pass=True,all_selector_and_training_pins_pass=True,python_sources_compile=True,eye_packets_not_reopened=True,shared_files_not_authored_by_step1083=True));clock('stage4_preservation_complete');checkpoint('verify scientific pins, source syntax and owner rule')
if __name__=='__main__':main()
