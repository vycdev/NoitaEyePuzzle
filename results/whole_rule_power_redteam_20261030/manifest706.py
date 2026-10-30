"""Pin the task's explicit read closure and owned outputs, excluding this manifest."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon34_20261030');old=Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
inputs=[ROOT/'AGENTS.md',ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/MARATHON34_RETURN_DELAY_WITHOUT_PASSAGE_DELAY_20261030.md',Path('/Users/vycdev/eyeloop/prompts/iter680_task.md')]
inputs += [source/x for x in ('THEORY.md','PROTOCOL.json','power685.py','audit_power685.py','POWER_AUDIT.json','analysis685.py','common685.py','second685.py','FINALIZER_CONTROLS.json','stage2_685.py')]
inputs += [old/x for x in ('PROTOCOL.json','PROTOCOL_661.json','final661.py','study661.py','reducers644.py')]
owned=[p for p in D.rglob('*') if p.is_file() and 'generated' not in p.parts and p.name!='MANIFEST.json']
inputs += [source/p.relative_to(D) for p in owned if str(p.relative_to(D)).startswith('reused611/')]
inputs += [D/'generated/outcomes.jsonl']
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
# The deliberate shared implementation and its complete imported closure are byte-identical.
comparisons=[]
for rel in ['analysis685.py','common685.py','second685.py','PROTOCOL.json']+[str(p.relative_to(D)) for p in owned if str(p.relative_to(D)).startswith('reused611/')]:
 x,y=D/rel,source/rel;assert x.read_bytes()==y.read_bytes(),rel;comparisons.append(rel)
out={'source_and_bulk':[pin(p) for p in inputs],'owned_files':[pin(p) for p in sorted(owned)],'unmodified_source_copies':comparisons,'adapter_diffs':[],'scope':'Hashes cover named allowlisted files and imported closure only. The ignored 9 MB outcome file is regenerated locally; no raw Eye or private fixture is included.'}
(D/'MANIFEST.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
