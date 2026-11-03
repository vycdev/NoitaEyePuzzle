"""Second-tier books are fresh relative to all earlier gates AND main961."""
from dnam961_common import *
from dnam961_fresh_sources import ABC,natural
import re,urllib.request
BOOKS={27:[1560,1570,1580,1600]}
def main():
 clock('stage5_public_sources_before');start=time.monotonic();prior=read(R/'SOURCES_R2.json');excluded=set(prior['excluded_gate_book_ids'])|{x['book']for x in prior['books']}|{1540};assert not set(BOOKS[27])&excluded;rows=[]
 for bid in BOOKS[27]:
  rawp=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M)[1];assert'English'in lang,(bid,lang);a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z;text=' '.join(re.sub('[^a-z ]',' ',raw[a.end():z.start()].lower()).split());p=G/f'books/text{bid}.txt';p.write_text(text);rows.append(dict(book=bid,url=url,language=lang,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],raw_sha256=sha(rawp),text_sha256=sha(p),characters=len(text)))
 write(R/'SOURCES_T2.json',dict(label='PASS',books=rows,earlier_book_ids=sorted(excluded),no_overlap_with_main961_or_936_960_gates=True,source_audit='SOURCES_R2.json + SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json',normalization='same lowercasea-zSPACE, replace other chars withSPACE,collapse,verbatim word-aligned window per body'))
 charge('stage5_new_public_sources',time.monotonic()-start);clock('stage5_public_sources_checkpoint')
if __name__=='__main__':main()
