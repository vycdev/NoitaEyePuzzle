"""Alias check on exact retained public-source metadata, no input fitting."""
from cg1268_sources import *

def main():
 clock('stage0_linked_alias_completion',True);subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);index=audit();write(G/'audit_final.json',index);nums=set(index['numeric']);titles=set(index['titles']);strings=set(index['strings']);rows=[]
 for book in read(R/'SOURCES1268.json')['books']:
  conflicts=[]
  if norm(book['title'])in titles or norm(book['title'])in strings:conflicts.append('WHOLE_TITLE')
  if book['id'].startswith('PG:')and int(book['id'].split(':')[1])in nums:conflicts.append('EXACT_PG_ID')
  if set(book.get('PG_aliases',[]))&nums:conflicts.append('LINKED_PG_ALIAS')
  links=list(book.get('provider_links',[]))
  if book.get('metadata'):
   mp=ROOT/book['metadata']['path'];assert pin(mp)==book['metadata'];h=mp.read_text();links+=sorted(set(html.unescape(v)for v in re.findall(r'href="([^"]+)"',h)if any(z in v for z in ('wikisource.org','runeberg.org'))))
  for link in links:
   if norm(link)in strings:conflicts.append('LINKED_PROVIDER_ALIAS')
  assert pin(ROOT/book['body']['path'])==book['body'];rows.append(dict(id=book['id'],role=book['role'],provider_links=links,conflicts=conflicts))
 out=dict(utc=utc(),status='PASS'if all(not r['conflicts']for r in rows)else'CONFLICT',audit_revision=index['revision'],metadata_files=len(index['files']),through_requested_step=1267,before_any_fresh_plant=True,rows=rows,scope='Exact IDs, whole normalized titles and every retained linked PG/Runeberg/Wikisource alias; no author, anthology or unlinked translated-work independence claim.')
 dump('SOURCE_ALIAS_AUDIT1268',out);assert out['status']=='PASS',out;print('SOURCE_ALIAS_PASS',len(rows),len(index['files']),flush=True)
if __name__=='__main__':main()
