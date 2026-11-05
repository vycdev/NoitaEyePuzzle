"""Final source-ID/hash separation and actual-use metadata; no Eye input."""
from fs1076_common import *
def main():
 clock('source_audit_before');prior=read(G/'freshness_1076_inventory.json');forbidden=set(prior['ids'])|set(read(R/'FRESHNESS_SUPPLEMENT1076.json')['ids']);sources={};training=[];plants=[];bases=[R,R/'numeric'];fi=R/'finnish';roots=[R,fi]
 if(fi/'cohorts').exists():bases+=sorted(q for q in(fi/'cohorts').iterdir()if q.is_dir())
 for root in roots:
  p=root/'SOURCES1076.json'
  if p.exists():sources.update({z['book']:z for z in read(p)['rows']if z['status']=='PASS_TITLE_REVIEWED_PROSE'})
  p=root/'SELECTOR1076.json'
  if p.exists():training+=read(p)['training_ids']
 for base in bases:
  used=set()
  for phase in ['PILOT','GATE']:
   p=base/f'{phase}_INPUT1076.json'
   if p.exists():
    entries=read(p)['entries'];plants += [dict(book=z['book'],model=z['model'],phase=phase,base=str(base.relative_to(ROOT)))for z in entries];used.update(z['book']for z in entries)
  if(base/'RESERVATIONS1076.json').exists():
   x=read(base/'RESERVATIONS1076.json');x['used_ids']=sorted(set(x['used_ids'])|used|(set(training)if base==R else set()));write(base/'RESERVATIONS1076.json',x)
 ids=[x['book']for x in plants];assert len(ids)==len(set(ids));assert len(training)==len(set(training));assert not(set(ids)&set(training));assert not((set(ids)|set(training))&forbidden)
 th={sources[b]['normalized']['sha256']for b in training};ph={sources[b]['normalized']['sha256']for b in ids};assert not th&ph;assert not(th|ph)&set(prior['hashes'])
 for b in sorted(set(ids)|set(training)):
  for field in ['normalized','raw']:
   z=sources[b][field];assert sha(ROOT/z['path'])==z['sha256']
 if(fi/'RESERVATIONS1076.json').exists():
  x=read(fi/'RESERVATIONS1076.json');x['used_ids']=sorted({p['book']for p in plants if '/finnish/'in p['base']}|set(read(fi/'SELECTOR1076.json')['training_ids']if(fi/'SELECTOR1076.json').exists()else[]));write(fi/'RESERVATIONS1076.json',x)
 write(R/'SOURCE_AUDIT1076.json',dict(status='PASS',training_ids=training,plant_ids=ids,books=[dict(book=b,roles=['training']if b in training else['plant'],raw=sources[b]['raw'],normalized=sources[b]['normalized'])for b in sorted(set(ids)|set(training))],plants=plants,all_ids_disjoint=True,training_and_plant_normalized_hashes_disjoint=True,prior_inventory_disjoint=True,reservation1075_metadata_only=pin(R/'FRESHNESS_SUPPLEMENT1076.json'),before_grade_source_facts_preserved=True));clock('source_audit_complete',training_books=len(training),plants=len(plants))
if __name__=='__main__':main()
