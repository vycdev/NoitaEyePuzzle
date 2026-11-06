"""Fresh public prose; source constructor reads no Eye packet."""
from fd3b_1153_models import *
def fetch():
 clock('stage2_fresh_books_before');r=read(R/'RESERVATIONS1153.json');prior=set(read(G/'reservation_inventory.json')['hashes']);books=[];attempts=[]
 for bid in r['reserved_ids']:
  if len(books)==8:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=10).read();txt=raw.decode('utf-8-sig');meta=txt.split('*** START')[0]
   title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
   if not re.search(r'Language:\s*English',meta,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
   if re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_PROSE_TITLE'));continue
   body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',txt,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
   lines=[s for s in body.splitlines() if s.strip()];frac=sum(len(s)>55 for s in lines)/max(1,len(lines));normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
   if len(normal)<30000 or frac<.45:attempts.append(dict(book=bid,status='SHORT_OR_NON_PROSE',characters=len(normal),longline_fraction=frac));continue
   rp=G/f'books/PG{bid}.txt';np_=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np_.write_text(normal);assert sha(rp) not in prior and sha(np_) not in prior
   books.append(dict(book=bid,title=title,url=url,characters=len(normal),longline_fraction=frac,raw=pin(rp),normalized=pin(np_)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
 assert len(books)==8,attempts;r['used_ids']=[b['book'] for b in books];write(R/'RESERVATIONS1153.json',r)
 write(R/'SOURCES1153.json',dict(books=books,attempts=attempts,prior_metadata_hashes=len(prior),raw_normalized_disjoint=True,allocation='Books0..3 pilot;4..7 reserved for owner gate. Same case book across classes. No source from the gate is used during pilot.',qualification='Accessible committed used-ID/reservation/hash metadata only; protected/missing namespaces remain unassured.'))
 clock('stage2_fresh_books_complete',books=len(books))

def prose(seed,book):
 ns=dict(globals(),bank=lambda _:tuple(range(27)),glyph=lambda d,key,b,t,a:a,encode=lambda d,key,pt:copy.deepcopy(pt))
 defs(ROOT/'scripts/m96_1141_source.py',{'source'},ns)
 corpus=(ROOT/book['normalized']['path']).read_text()[:50000]
 return ns['source']({'bank_recipe':0},[],corpus,seed)

if __name__=="__main__":fetch()
