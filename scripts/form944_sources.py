"""Fresh public plant books; audit only explicit completed source catalogs."""
from form944_common import *
import urllib.request
CATALOGS=['small_key_gate_20261102/BOOKS.json','b2_crib_rung_20261102/PUBLIC_INPUTS.json','b2_eye_crib_20261102/SOURCES.json','short_rule_crib_20261102/SOURCES.json','h3_fullkey_20261102/BOOKS.json','short_rule_map_screen_20261102/BOOKS.json','a30_legal_gate_20261102/BOOKS.json','a30_legal_rules4_20261102/BOOKS.json','b2_engine_redteam_20261102/SOURCES.json','marathon59_decode_20261102/SOURCES.json','m60_eye_run_20261102/SOURCES.json','m61_gate_eye_20261102/SOURCES.json']
def main():
 clock('stage3_sources_before');t=time.monotonic();excluded=set();audits=[]
 def ids(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in ['book','book_id'] and isinstance(v,int):excluded.add(v)
    if k.isdigit() and int(k)>30 and isinstance(v,dict) and 'url' in v:excluded.add(int(k))
    ids(v,k)
  elif isinstance(x,list):
   if key in ['T','C','H','P','excluded_books']:excluded.update(v for v in x if isinstance(v,int) and v>30)
   for v in x:ids(v,key)
  elif isinstance(x,str):
   excluded.update(int(s) for s in re.findall(r'(?:epub/|ebooks/|pg)(\d+)',x))
 for rel in CATALOGS:
  p=ROOT/'results'/rel;ids(read(p));audits.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
 rows=[]
 for A,bid in [(27,805),(27,863),(30,70007),(30,46758)]:
  assert bid not in excluded,('PLANT_BOOK_ALREADY_USED',bid)
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
  raw=urllib.request.urlopen(url,timeout=60).read();p.write_bytes(raw);text=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.*)',text,re.M);lang=re.search(r'^Language:\s*(.*)',text,re.M);assert lang and ('English' if A==27 else 'Finnish') in lang[1]
  start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert start and end
  normalized=normalize(text[start.end():end.start()],A);dest=G/f'books/plant{bid}.txt';dest.write_text(normalized);assert len(normalized)>20000
  rows.append(dict(A=A,book=bid,title=title[1],url=url,raw_sha256=sha(p),normalized_sha256=sha(dest),characters=len(normalized),path=str(dest.relative_to(ROOT)),disjoint_from_completed_919_943_source_catalogs=True))
 write(R/'PLANT_SOURCES.json',dict(rows=rows,catalogs=audits,excluded_books=sorted(excluded),scope='Public-book IDs disjoint from all named completed crib/key/map/M59/M60/M61 catalogs;941/942 in-progress outputs and longjob requests were not accessed.'))
 charge('stage3_fresh_public_sources',time.monotonic()-t);clock('stage3_sources_complete',books=[r['book'] for r in rows])
if __name__=='__main__':main()
