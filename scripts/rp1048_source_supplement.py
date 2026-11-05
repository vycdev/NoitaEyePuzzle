"""Close source-only1009provenance before the new pilot; no scientific payloads."""
from rp1048_common import *
clock('stage1_source_provenance_supplement')
p=locate(ROOT/'results/finnish_wordstart_1009_20261104/PINS1009.json');x=read(p);ids=set()
def walk(v,key='',trail=''):
 if isinstance(v,dict):
  for k,z in v.items():walk(z,k.lower(),trail+'/'+key)
 elif isinstance(v,list):
  if any(z in trail+'/'+key for z in ['book','reserv','used_ids','source_ids']):ids.update(z for z in v if type(z)is int and 10<z<100000)
  for z in v:walk(z,key,trail)
 elif type(v)is int and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(v)
 elif isinstance(v,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',v)))
walk(x);r=read(R/'RESERVATIONS1048.json');selected={b['book']for b in r['selected']};assert not ids&selected
r.update(source_only1009=pin(p),source_only1009_ids=sorted(ids),coverage=sorted(set(r['coverage'])|{1009}),missing_steps=[i for i in r['missing_steps']if i!=1009],status='ACCESSIBLE_AUDIT_COMPLETE_WITH_FORBIDDEN1045_1047_GAPS');write(R/'RESERVATIONS1048.json',r)
write(R/'SOURCE_SUPPLEMENT1048.json',dict(status='PASS',metadata=pin(p),ids=sorted(ids),selected_overlap=[],forbidden_namespaces_read=False))
