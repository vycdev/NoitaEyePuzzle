"""Fresh public books and realistic plaintext opening/copy framing."""
from ra1156_common import *
OPEN=[24,24,24,5,9,5,20,20,20]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
ALPH={'A27':ABC};CACHE={}
def validate_framing(x):
 assert list(map(len,x))==L
 assert all(lcp(x[i],x[j])==f for i,j,f in TREE)
defs(ROOT/'scripts/n1x995_source.py',{'packet','provenance'},globals())
def fetch(bid):
 bid=int(bid);url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
 try:
  raw=urllib.request.urlopen(url,timeout=15).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0]
  title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
  if not re.search(r'Language:\s*English',meta,re.I):raise ValueError('NON_ENGLISH')
  if re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):raise ValueError('NON_PROSE_TITLE')
  body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
  lines=[s for s in body.splitlines() if s.strip()];frac=sum(len(s)>55 for s in lines)/max(1,len(lines))
  normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
  if len(normal)<30000 or frac<.45:raise ValueError('SHORT_OR_NON_PROSE')
  rp=G/f'books/PG{bid}.txt';np=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np.write_text(normal)
  out=dict(status='ELIGIBLE',book=bid,title=title,url=url,characters=len(normal),longline_fraction=frac,raw=pin(rp),normalized=pin(np))
 except Exception as e:out=dict(status='REJECTED_OR_FETCH_FAILED',book=bid,error=str(e))
 write(G/f'books/FETCH{bid}.json',out)
def sources():
 from ra1156_admin import before,bounded
 before('stage1_sources');books=[];attempts=[]
 for bid in read(R/'RESERVATIONS1156.json')['reserved_ids']:
  if len(books)==8:break
  c=bounded('ra1156_sources.py',['fetch',str(bid)]);assert c['status']=='DONE',c
  row=read(G/f'books/FETCH{bid}.json');attempts.append(row)
  if row['status']=='ELIGIBLE':books.append(row)
 assert len(books)==8,('EXTERNAL_PUBLIC_BOOK_AVAILABILITY',attempts)
 write(R/'SOURCES1156.json',dict(books=books,attempts=attempts,roles=dict(calibration=[b['book'] for b in books[:2]],pilot=[b['book'] for b in books[2:4]],gate=[b['book'] for b in books[4:]]),constructor=pin(ROOT/'scripts/n1x995_source.py'),framing=pin(ROOT/'results/chainkey_1144_20261106/OPENINGTREE1144.json'),qualification='Verbatim prose windows with joins, literal plaintext opening trie and18copiedblocks. Independent random body dials retained; ciphertext openings/copy relabellings are diagnostics, not imposed on key draws. Gate books fetched but not used to construct any packet before gate freeze.'))
 r=read(R/'RESERVATIONS1156.json');r['used_ids']=[b['book'] for b in books];write(R/'RESERVATIONS1156.json',r)
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
