"""Recheck cached allowed metadata; never access a protected namespace."""
from lf1046_common import *
clock('freshness_supplement_before')
z=read(G/'reservation_inventory.json');ids=set(z['all_mentioned_ids']);added=set()
def book_ids(value):
 if isinstance(value,dict):
  for k,v in value.items():
   if k.lower()in {'id','book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(v).isdigit():added.add(int(v))
   if isinstance(v,(list,dict)):book_ids(v)
 elif isinstance(value,list):
  for v in value:
   if str(v).isdigit():added.add(int(v))
   elif isinstance(v,(list,dict)):book_ids(v)
for f in z['fields']:
 if f['field'].lower().split('/')[-1]=='books':book_ids(f['value'])
ids.update(added);r=read(R/'RESERVATIONS1046.json');selected={b['book']for b in r['books']};assert not selected&ids,('RESERVED_BOOK_OVERLAP',selected&ids)
r.update(status='RESERVED_UNPLANTED_ACCESSIBLE_AUDIT_CLEAR',gate_eligibility='No owner gate admitted. A future admitted gate must refresh reservations, including1045onlyif separately authorized; this task forbids that namespace.',supplemental_nested_book_ids=sorted(added-set(z['all_mentioned_ids'])))
write(R/'RESERVATIONS1046.json',r)
write(R/'FRESHNESS_SUPPLEMENT1046.json',dict(status='PASS_ACCESSIBLE_METADATA',input=pin(G/'reservation_inventory.json'),explicit_books_fields=sum(f['field'].lower().endswith('/books')for f in z['fields']),nested_id_values_added=sorted(added-set(z['all_mentioned_ids'])),selected_ids=sorted(selected),overlap=[],forbidden1045_access=False,limitation=r['missing_metadata_explanation']))
clock('freshness_supplement_complete',selected=sorted(selected),nested_ids_added=len(added-set(z['all_mentioned_ids'])))
