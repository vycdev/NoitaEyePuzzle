from rp1048_common import *
import urllib.request,unicodedata
clock('stage0_sources_start')
reserved=read(R/'RESERVATIONS1048.json');ids=set(reserved['used_or_reserved_ids']);bannedhash=set(read(G/'reservation_inventory.json')['hashes']);books=[];reject=[]
for a,language in [(27,'English'),(30,'Finnish')]:
 if a==27:candidates=list(range(58500,59000))
 else:
  raw=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read();(G/'books/fi_catalog.html').write_bytes(raw)
  candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',raw))))
 random.Random(1048000100+a).shuffle(candidates)
 chosen=[]
 for bid in candidates:
  if bid in ids:continue
  try:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';data=urllib.request.urlopen(url,timeout=20).read();raw=data.decode('utf-8-sig')
   st=re.search(r'\*\*\* START OF .*?\*\*\*',raw);en=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
   assert st and en and lang and lang[1].strip()==language,'language/header'
   body=unicodedata.normalize('NFC',raw[st.end():en.start()].lower())
   if a==27:body=''.join(c for c in unicodedata.normalize('NFKD',body)if not unicodedata.combining(c))
   norm=' '.join(re.sub('[^'+ALPH[a][:-1]+']+',' ',body).split());norm=re.sub(r'(.)\1+',r'\1',norm)
   assert len(norm)>=120000,'short';hh={hashlib.sha256(data).hexdigest(),hashlib.sha256(norm.encode()).hexdigest()};assert not hh&bannedhash,'hash collision'
   (G/f'books/pg{bid}.txt').write_bytes(data);(G/f'books/A{a}_{bid}.txt').write_text(norm)
   rec=dict(A=a,book=bid,role='calibration'if len(chosen)<2 else'pilot',url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw=pin(G/f'books/pg{bid}.txt'),normalized=pin(G/f'books/A{a}_{bid}.txt'))
   chosen.append(rec);books.append(rec);ids.add(bid);bannedhash|=hh;print('selected',a,bid,rec['role'],flush=True)
  except Exception as e:reject.append(dict(A=a,book=bid,reason=str(e)))
  if len(chosen)==6:break
 assert len(chosen)==6,('PUBLIC_SOURCE_UNAVAILABLE',a)
reserved.update(selected=books,reserved_ids=[b['book']for b in books],used_ids=[],rejected=reject,normalization='NFC lowercase;ENaccentfold;nonalphabet collapsed tospace;adjacent doubles collapsed, matching1019pilot source convention; corpus seams disclosed')
write(R/'RESERVATIONS1048.json',reserved)
clock('stage0_sources_complete')
