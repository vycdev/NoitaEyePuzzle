"""Audit string-valued book IDs in the already allowlisted committed metadata."""
from as1051_common import *
def main():
 clock('freshness_string_id_audit');res=read(R/'RESERVATIONS1051.json');inv=read(G/'freshness_inventory.json');ids=set(res['used_or_reserved_book_ids']);initial=set(ids);seen=set();mentions=[]
 def scan(x,key='',trail='',source='',from_list=False):
  context=trail+'/'+key
  if isinstance(x,dict):
   for k,v in x.items():scan(v,k.lower(),context,source)
  elif isinstance(x,list):
   for v in x:scan(v,key,trail,source,True)
  elif isinstance(x,(int,str))and not isinstance(x,bool):
   if not str(x).isdigit()or not 10<int(x)<100000:return
   explicit=key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']or(key=='id'and'book'in trail)
   listed=from_list and (any(z in key for z in ['used_ids','used_book_ids','source_ids','book_ids','books','reserv'])or(key.endswith('ids')and any(z in context for z in ['book','reserv','source'])))
   if explicit or listed:
    ids.add(int(x))
    if isinstance(x,str):mentions.append(dict(path=source,key=key,book=int(x)))
 for row in inv['files']:
  if row['sha256']in seen:continue
  seen.add(row['sha256']);head=res['heads'][row['clone']];path=Path(row['clone'])/row['path'];raw=path.read_bytes()if path.is_file()else b''
  if hashlib.sha256(raw).hexdigest()!=row['sha256']:raw=subprocess.check_output(['git','show',head+':'+row['path']],cwd=row['clone'])
  assert hashlib.sha256(raw).hexdigest()==row['sha256'];scan(json.loads(raw),source=row['path'])
 write(G/'freshness_string_id_mentions.json',mentions)
 write(R/'FRESHNESS_SUPPLEMENT1051.json',dict(status='PASS',original_reservations=pin(R/'RESERVATIONS1051.json'),same_frozen_allowlist=True,unique_metadata_replayed=len(seen),original_ids=len(initial),augmented_ids=len(ids),new_ids=sorted(ids-initial),string_book_mentions=len(mentions),mentions=pin(G/'freshness_string_id_mentions.json'),reserved_gate_candidates_disjoint=not bool(set(res['reserved_gate_candidates'])&ids),used_or_reserved_book_ids=sorted(ids),fresh_gate_plants_generated=0,scope='Book-ID representation audit only; no protected aliases, book prose, solver inputs, outputs or answer files opened. Original reservations preserved. Live delta required if pilot admits a gate.'))
 clock('freshness_string_id_complete',additional_ids=len(ids-initial))
if __name__=='__main__':main()
