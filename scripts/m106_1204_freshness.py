"""Conservative reservation correction and prospective public-book replacement.

Original freezes and outputs are preserved. Replacement books are not authority
to repeat Eye calls or regrade exposed solver outputs as fresh trials.
"""
from m106_1204_common import *
import urllib.request,html,unicodedata,difflib

EN=[(34901,'panel'),(78342,'panel'),(2641,'pilot'),(25344,'gate'),(78000,'gate'),(3268,'calibration'),(3207,'spare')]
FI=[('huwimetsa','panel'),('wahingolli','panel'),('tiibetissa','pilot'),('gronlannin','gate'),('pimejapakk','gate'),('pohamerika','calibration'),('djviipurin','spare')]

def normalize(s):
 return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()

def audit():
 inv=read(G/'reservation_inventory.json');union=set();where=collections.defaultdict(list);pins=[]
 def visit(v,field,path):
  if isinstance(v,dict):
   for k,x in v.items():visit(x,k,path+'/'+k)
  elif isinstance(v,list):
   for i,x in enumerate(v):visit(x,field,path+'/'+str(i))
  elif type(v)==int and 0<=v<100000 and any(t in field.lower()for t in('book','spare','ids')):
   union.add(v);where[v].append(path)
 selected=read(R/'SOURCES1204.json')['books'];overlaps=[]
 for f in inv['files']:
  visit(read(ROOT/f),'',f);pins.append(pin(ROOT/f))
 for x in selected:
  if x['book']in union:overlaps.append(dict(book=x['book'],language=x['language'],role=x['role'],locations=where[x['book']]))
 fi=set(map(int,re.findall(r'/ebooks/(\d+)',(G/'books/finnish_catalog.html').read_text())))
 out=dict(utc=utc(),status='ORIGINAL_BOOK_FRESHNESS_FAILED',original_selected=14,overlap_books=len(overlaps),overlaps=overlaps,strict_union_count=len(union),current_Finnish_catalog_ids=len(fi),unreserved_current_Finnish_catalog_ids=sorted(fi-union),reservation_metadata=pins,omitted_field='prior_ids',cause='The initial parser omitted inherited prior_ids. Legacy collectors accumulate every integer under ids/book lists; inherited unions contain 0,1,2 and other non-book values. Conservatively honor the complete union rather than discard it.',consequence='Original admission, R/C12 and tail results are descriptive only, not compliant fresh-book validation. No owner gate ran; no retroactive Eye permission or extra Eye call. Preserve all old freezes/results.',replacement='Reserve independent non-Gutenberg Finnish works and unused English books before any replacement plants; evaluate unchanged models separately. No source tuning using Eye outputs.')
 dump('FRESHNESS_CORRECTION1204',out);write(G/'strict_reservation_union.json',sorted(union));return union,inv['files']

def fetch():
 clock('freshness_replacement_reservation_start');union,files=audit();rawmeta='\n'.join((ROOT/p).read_text()for p in files)
 assert all(b not in union for b,_ in EN)
 assert all(('runeberg.org/'+b+'/')not in rawmeta and ('"'+b+'"')not in rawmeta for b,_ in FI)
 # Corpus choice is fixed before downloading bodies or drawing scored packets.
 dump('RESERVATIONS1204_V2',dict(utc=utc(),English=[dict(book=b,role=r)for b,r in EN],Finnish=[dict(book='RB:'+b,role=r,url='https://runeberg.org/'+b+'/')for b,r in FI],strict_previous_union=pin(G/'strict_reservation_union.json'),seeds=[1204700000,1204799999],scope='Conservative inherited numeric unions plus exact provider/work URL and title checks; separate works, not a provider relabel of an earlier Gutenberg title.',original_freshness_failed=True,no_additional_Eye_calls=True,no_gate_credit=True))
 folder=G/'books/freshness_repair';folder.mkdir(exist_ok=True);books=[];attempts=[]
 for b,r in EN:
  url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt';p=folder/f'PG{b}.raw.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  s=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
  head=s[:a.start()];assert 'English'in re.search(r'^Language:\s*(.+)',head,re.M)[1];body=folder/f'PG{b}.body.txt';body.write_text(s[a.end():z.start()]);books.append(dict(book=b,role=r,language='EN',title=re.search(r'^Title:\s*(.+)',head,re.M)[1],url=url,raw=pin(p),body=pin(body),fresh_strict_numeric_union=True))
 catalog=(G/'books/finnish_catalog.html').read_text();titles=[html.unescape(re.sub('<[^>]+>',' ',x))for x in re.findall(r'<a href="/ebooks/\d+"[^>]*>(.*?)</a>',catalog,re.S)];titles=list(dict.fromkeys(titles))
 for b,r in FI:
  index=folder/(b+'.index.html')
  if not index.exists():index.write_bytes(urllib.request.urlopen('https://runeberg.org/'+b+'/',timeout=30).read())
  title=html.unescape(re.search('<title>(.*?)</title>',index.read_text(),re.S)[1]);nearest=sorted(titles,key=lambda t:difflib.SequenceMatcher(None,normalize(t),normalize(title)).ratio(),reverse=True)[:3]
  assert normalize(title)not in {normalize(t)for t in titles};assert normalize(title)not in normalize(rawmeta)
  url='https://runeberg.org/download.pl?mode=ocrtext&work='+b;p=folder/(b+'.ocr.raw.txt')
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_bytes()
  try:s=raw.decode('utf-8-sig');encoding='utf-8'
  except UnicodeDecodeError:s=raw.decode('latin1');encoding='latin1'
  assert len(s)>10000 and '<html'not in s[:500].lower();body=folder/(b+'.body.txt');body.write_text(html.unescape(re.sub('<[^>]+>',' ',s)))
  # Strip provider OCR presentation tags; retain spelling and page artefacts.
  books.append(dict(book='RB:'+b,role=r,language='FI',title=title,url=url,public_index='https://runeberg.org/'+b+'/',raw=pin(p),body=pin(body),index=pin(index),encoding=encoding,corpus='Complete publicly downloadable Finnish OCR, author/translator/publication metadata retained in index; original spelling/OCR errors retained.',Gutenberg_nearest_titles=nearest,fresh_work_in_checked_reservations=True))
 dump('SOURCES1204_V2',dict(utc=utc(),books=books,original_replaced_for_book_freshness=True,source_law='Same pinned normalization, segmented word-boundary/tree/mask/copied-core law; no model/cap/score changes.',not_gate_credit=True));clock('freshness_replacement_books_complete');checkpoint('conservative book freshness correction and replacement public sources reserved')

if __name__=='__main__':fetch()
