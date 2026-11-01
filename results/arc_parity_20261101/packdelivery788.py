print('788_PACK_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
import re
checkpoint('delivery_pack_before')
p=D/'ADAPTER_IMPORT.json';v=read(p)
if 'full_plans' not in v:
 full=G/'adapter_import_full.json';write(full,v)
 summary=dict(ok=v['ok'],books=v['books'],full_plans=dict(path=str(full.relative_to(ROOT)),sha256=filehash(full),bytes=full.stat().st_size),scope='Exact source plans preserved in hash-bound ignored bulk; not a measurement change.')
 for k in ['SB3L_plan','F1L_plan','FSL_plan']:
  q=v[k];summary[k]=dict(sha256=digest(q),keys=sorted(q),back3x=q['back3x'],class_histogram=q['class_histogram'])
 write(p,summary)
if not (D/'DELIVERY_PACK.json').exists():
 ideas=ROOT/'notes/IDEAS.md';s=ideas.read_text();a=s.index('### Administrative fold:');b=s.index('<!-- arc-family step787 -->');part=s[a:b];fixed=re.sub(r'\]\(\.\./([^)]*)\)',r'](\1)',part);ideas.write_text(s[:a]+fixed+s[b:])
write(D/'DELIVERY_PACK.json',dict(adapter_full_sha256=read(p)['full_plans']['sha256'],measurements_changed=False,administrative_links_rebased_from_pending_to_notes=True,scope='Metadata packaging and moved-document relative links only; no scientific repair.'))
checkpoint('delivery_pack_complete')
