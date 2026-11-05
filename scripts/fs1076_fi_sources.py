"""Fresh public Finnish prose reservation; no puzzle input access."""
from fs1076_common import *
FR=R/'finnish';FR.mkdir(exist_ok=True)
APPROVED={46575,52554,52961,58291,19125,53470,14894,52922,75929,62245,14505,65281,54458,53237,16533,52658,50250,75789,76589,60274,75278,59098,47686,67588,45197,70890,54249,73276,15692,38651,57053,51673,58630,74204,38473,73592,55411,63043,73494,51401,53454,47545,60800,53721,39491,72857,16774,18966,69695,34584,50541,15395,71288,48777,47539,53410,72377,76381,59915,43962,51157,24445,49578,42107,51602,56916,61379,20466,14807,39418,49040,34514,58055,41442,49825,62031,71662,76218}
APPROVED-={58291,15692}
def fetch():
 clock('finnish_sources_before');res=read(FR/'RESERVATIONS1076.json');prior=read(G/'freshness_1076_inventory.json');rows=[];alphabet='abcdefghijklmnopqrstuvwxyzäöå '
 for e in res['books']:
  b=e['book']
  if b not in APPROVED:continue
  rawp=G/f'books/FI_PG{b}.raw.txt';p=G/f'books/A30_{b}.txt';url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'
  try:
   if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);title=title[1].strip()if title else e['title'];assert lang and lang[1].strip()=='Finnish','LANGUAGE'
   assert not re.search(r'(näytelm|näytöks|komedia|murhenäyt|huvinäyt|runo|runoja|runot|laulu|säveliä|elegia|sanakirja|hakemisto)',title,re.I),'NON_PROSE_TITLE'
   start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end,'MARKERS'
   assert not re.search(r'(?i)\b(?:näytelmä|näytös|huvinäytelmä|murhenäytelmä|komedia|runoja|runot|runoelma|sanakirja|hakemisto)\b',raw[start.end():start.end()+2200]),'TITLE_PAGE_GENRE_REVIEW'
   text=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());normal=' '.join(''.join(c if c in alphabet else' 'for c in text).split());assert len(normal)>=20000,'SHORT';p.write_text(normal);assert sha(p)not in prior['hashes']and sha(rawp)not in prior['hashes'],'REUSED_HASH';row=dict(book=b,status='PASS_TITLE_REVIEWED_PROSE',language='Finnish',title=title,url=url,characters=len(normal),normalized=pin(p),raw=pin(rawp))
  except Exception as ex:row=dict(book=b,status='FETCH_OR_PREFLIGHT_FAILED',title=e['title'],error=repr(ex))
  rows.append(row);write(FR/'SOURCES1076.json',dict(rows=rows,used_ids=[],before_plants=True));print('FI_SOURCE',b,row['status'],row['title'],flush=True)
  if sum(r['status']=='PASS_TITLE_REVIEWED_PROSE'for r in rows)>=38:break
 good=[r['book']for r in rows if r['status']=='PASS_TITLE_REVIEWED_PROSE'];assert len(good)>=38,len(good)
 write(FR/'SOURCES1076.json',dict(rows=rows,used_ids=[],before_plants=True,title_review='Explicit prospective prose-only title whitelist; reject Finnish play,verse,song,phrasebook,dictionary/index indicators; header languageFinnish,public START/END,at least20000normalized characters.',alphabet=alphabet,allocation=dict(training=good[:6],pilot={m:good[6+8*i:10+8*i]for i,m in enumerate(['RANK7','ROTATE7','FOLD11','WEAVE3'])},gate={m:good[10+8*i:14+8*i]for i,m in enumerate(['RANK7','ROTATE7','FOLD11','WEAVE3'])})))
 clock('finnish_sources_complete',books=len(good))
def catalogue():
 clock('finnish_reservation_before');inv=read(G/'freshness_1076_inventory.json');used=set(inv['ids'])|set(read(R/'FRESHNESS_SUPPLEMENT1076.json')['ids'])|set(read(R/'RESERVATIONS1076.json')['reserved_ids']);titles={};cats=[]
 for offset in [901,926,951,976,1001]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.finnish&sort_order=downloads&start_index={offset}';p=G/f'fi_catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=30).read());cats.append(dict(url=url,pin=pin(p)))
  for b,title in re.findall(r'href="/ebooks/(\d+)"[^>]*>.*?<span class="title">(.*?)</span>',p.read_text(),re.S):
   b=int(b)
   if b not in used:titles[b]=re.sub('<[^>]+>','',title)
 ids=sorted(titles);random.Random(1076800000).shuffle(ids)
 write(FR/'RESERVATIONS1076.json',dict(status='RESERVED_BEFORE_FINNISH_PLANTS',reserved_ids=ids,used_ids=[],books=[dict(book=b,title=titles[b],A=30,language='fi',role='prospective_Finnish_prose_or_training')for b in ids],catalogues=cats,prior_inventory=pin(G/'freshness_1076_inventory.json'),before_plants=True))
 clock('finnish_catalogue_reserved',books=len(ids));print(canon([(b,titles[b])for b in ids]),flush=True)
if __name__=='__main__':globals()[sys.argv[1]if len(sys.argv)>1 else'catalogue']()
