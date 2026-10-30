"""Select only explicitly named NAT rows from authenticated JSONL carriers."""
import hashlib,json,re
from pathlib import Path
import comparator as C
PAT=re.compile(rb'"id"\s*:\s*"NAT"\s*,\s*"trial"\s*:\s*([0-9]+)\s*[,}]')
def select(path,ids,pin):
 wanted=set(ids); found={}; h=hashlib.sha256(); size=0
 with Path(path).open('rb') as f:
  for line in f:
   h.update(line);size+=len(line);m=PAT.search(line)
   if m and int(m.group(1)) in wanted:
    trial=int(m.group(1))
    if trial in found:raise ValueError('duplicate selected ID '+str(trial))
    raw=C.parse(line); native=json.loads(line)
    if raw['id']!='NAT' or raw['trial'].value!=trial:raise ValueError('identity')
    found[trial]=(raw,native)
 if (size,h.hexdigest())!=(pin['bytes'],pin['sha256']):raise ValueError('carrier pin mismatch')
 if set(found)!=wanted or len(ids)!=len(wanted):raise ValueError('missing or duplicate requested IDs')
 return [found[i] for i in ids]
