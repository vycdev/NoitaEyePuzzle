from cwg956_common import *
def main():
 current=read(R/'SOURCES.json');queue=[x['path']for x in current['audit']];seen=set();titles={};hashes={}
 def title(s):return re.sub(r'[^a-z0-9]','',s.lower())
 while queue:
  rel=queue.pop(0)
  if rel in seen:continue
  assert rel.startswith('results/')and rel.endswith('.json')and not any(x in rel for x in ['a27_eye_run_952','a30_queue_954','m62_a30_20261103','scratch/','private'])
  seen.add(rel);doc=read(ROOT/rel)
  for rec in (doc.get('books',[])if isinstance(doc,dict)else doc):
   if isinstance(rec,dict):
    if rec.get('title'):titles.setdefault(title(rec['title']),[]).append(dict(path=rel,book=rec.get('book'),title=rec['title']))
    for field in ['normalized_sha256','raw_sha256']:
     if rec.get(field):hashes.setdefault(rec[field],[]).append(dict(path=rel,book=rec.get('book'),field=field))
  for rec in (doc.get('audit',[])if isinstance(doc,dict)else []):
   if isinstance(rec,dict)and rec.get('path'):queue.append(rec['path'])
 matches=[]
 for rec in current['books']:
  match=titles.get(title(rec['title']),[])+hashes.get(rec['normalized_sha256'],[])+hashes.get(rec['raw_sha256'],[])
  if match:matches.append(dict(book=rec['book'],matches=match))
 assert not matches,('SOURCE_ALIAS',matches)
 write(R/'SOURCE_FRESHNESS_AUDIT.json',dict(label='PASS',exact_receipts=sorted(seen),books=[dict(book=x['book'],title=x['title'])for x in current['books']],title_and_hash_aliases=matches,unpublished952_954_not_accessed=True,limitation='Only allowed published compact source inventories can be checked.'))
if __name__=='__main__':main()
