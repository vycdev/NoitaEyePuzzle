print('774_FORMAT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
old=read('FINAL_LABEL.json');(D/'generated/preformat_FINAL_LABEL.json').write_bytes((D/'FINAL_LABEL.json').read_bytes());(D/'generated/preformat_TABLES.md').write_bytes((D/'TABLES.md').read_bytes())
proof=[]
for path in sorted((D/'generated/fixtures').glob('*.rows.json')):
 base=str(path.relative_to(D)).removesuffix('.rows.json');statepath=D/(base+'.ledger.json');rows=read(base+'.rows.json');census=read(base+'.census.json') if (D/(base+'.census.json')).exists() else [];value=finalize(statepath,rows,census);validate(value);text=render(value);assert value['label'] in text and value['toy'] in text;proof.append(dict(fixture=base,values_sha=objsha(value),renderer_sha=hashlib.sha256(text.encode()).hexdigest()))
assert len(proof)==14
repairs=read('REPAIRS.json');repairs.append(dict(stage='delivery',kind='formatting',counted=True,issue='The renderer displayed unscheduled CaDiCaL/cell combinations as zero rows and exposed raw None/float representations.',fix='Omit combinations with scheduled=0, print NOT_RUN for scheduled-but-unstarted combinations, use an em dash for absent event medians, and display CPU with six decimals. Finalizer values and every measured field remain canonically identical.',values_changed=False,proof='FORMAT_PROOF.json'));save('REPAIRS.json',repairs)
state=ledger_load(D/'CONTROL_LEDGER.json');state['repairs']={kind:sum(r.get('counted',False) and r['kind']==kind for r in repairs) for kind in ['logic','no_value','formatting']};seal_state(state)
new=finalize(D/'CONTROL_LEDGER.json',read('GRADE_ROWS.json'),read('CENSUS_ROWS.json'));assert objsha(new)==objsha(old);save('FINAL_LABEL.json',new);(D/'TABLES.md').write_text(render(new));save('FORMAT_PROOF.json',dict(fixtures=proof,final_values_identical=True,old_sha=objsha(old),new_sha=objsha(new),measured_outputs_unchanged=True))
# Preserve the first validation rebuild rather than deleting or overwriting it.
(D/'generated/empty_rebuild').rename(D/'generated/empty_rebuild_preformat')
clock('format_checkpoint')
