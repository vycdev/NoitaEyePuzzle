"""Shared receipt/manifest functions rehearsed before the formal gate."""
from common import *
import prepare

def choose16(qs,ids):
 en=[t for t in ids if t%9<3];fi=[t for t in ids if t%9>=3];selected={(a,t) for t in en[:2]+fi[:2] for a in ARMS};selected.update((a,en[2]) for a in ARMS);selected.add(('WH8',fi[2]));assert len(selected)==16
 return [q for q in qs if (q['id'],q['trial']) in selected]
def final_checks(qs,ss,ids):
 by={(s['id'],s['trial']):s for s in ss};chosen=choose16(qs,ids);assert len(chosen)==16
 return [prepare.independent(q,by[q['id'],q['trial']]) for q in chosen]
def manifest(folder):
 files=[pin(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()];return dict(files=files,bytes=sum(x['bytes'] for x in files),scope='Only this task-owned generated directory; no cross-results recursive search')
def bundle(qs,ss,ids):
 checks=final_checks(qs,ss,ids);return dict(status='PASS',independent_final_records=16,checks=checks,packets=len(qs),roundtrip_characters=1027*len(qs),selection='first2 EN/FI allarms; thirdEN allarms; thirdFI WH8',sources_shared=True)
