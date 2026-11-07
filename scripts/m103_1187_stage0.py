"""Pins, explicit administrative reservations, public sources and own-child preflight."""
from m103_1187_common import *
import urllib.request,unicodedata

def sources():
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/RESERVE*.json'],text=True).splitlines()
 paths=[p for p in paths if re.fullmatch(r'(?:RESERVATIONS?|RESERVE)[_0-9A-Za-z-]*\.json',Path(p).name,re.I) and not any(x in p for x in ('bk1184','binact_1184','cd1186','coldecay_1186'))]
 ids=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('book','ids')):ids.update(v for v in x if type(v)==int and v<100000)
   for v in x:collect(v,k)
  elif type(x)==int and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
 for p in paths:
  raw=(ROOT/p).read_bytes();collect(json.loads(raw));audit.append(pin(p))
 page=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=20).read().decode();fi=list(dict.fromkeys(map(int,re.findall(r'/ebooks/(\d+)',page))))
 books=[];attempts=[]
 for language,candidates in [('English',range(76606,76700)),('Finnish',fi)]:
  for bid in candidates:
   if sum(x['language']==language for x in books)>=2:break
   if bid in ids and language!='Finnish':continue
   if language=='Finnish' and bid not in (13663,10480):continue
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   try:
    raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');lg=re.search(r'^Language:\s*(.+)',s,re.M);title=re.search(r'^Title:\s*(.+)',s,re.M)
    if not lg or language not in lg[1]:continue
    a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
    body=s[a.end():z.start()].lower();alphabet='abcdefghijklmnopqrstuvwxyz ' if language=='English' else 'abcdefghijklmnopqrstuvwxyzåäö '
    body=re.sub('[^'+alphabet[:-1]+']+',' ',body).strip()
    if len(body)<15000:continue
    rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(body)
    books.append(dict(book=bid,title=title[1].strip(),fresh_book=bid not in ids,language=language,alphabet=alphabet,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,language,title[1],flush=True)
   except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 write(R/'SOURCES1187.json',dict(books=books,attempts=attempts,complete=len(books)==4))
 write(R/'RESERVATIONS1187.json',dict(books=[b['book'] for b in books],prior_metadata=audit,prior_ids=sorted(ids),Finnish_freshness='All3695currentFinnishcatalogIDs occur in inherited administrative reservation unions; reuse13663/10480fornewseedA30descriptivebands,nofreshFinnishbookclaim',scope='Only explicit reservation basenames in this checkout; protected1184/1186 excluded; no universal freshness claim',dev_plants=list(range(1187100000,1187100004)),nulls=list(range(1187150000,1187150004)),gate_plants=list(range(1187400000,1187400004)),gate_nulls=list(range(1187450000,1187450004)),parent_nulls=list(range(1187300000,1187300004)),random_start=1187600000))
 assert len(books)==4

def main():
 clock('stage0_start');rows=[]
 for script,args,cap,mem,want in [('m103_1187_dummy_exact.py',[],20,1024**3,'EXIT'),('m103_1187_dummy.py',['large'],20,1024**3,'MEMORY'),('m103_1187_dummy.py',['sleep'],3,1024**3,'TIME')]:
  x=child('scripts/'+script,args,cap,'preflight_'+want,mem);rows.append(x);assert x['reason']==want
 write(R/'PREFLIGHT1187.json',dict(passed=True,rows=rows,monitor='libproc direct own child and wait4; foreground timed child; no ps/top',workers=1,threads=1))
 cr=child('scripts/m103_1187_stage0.py',['sources'],240,'sources');assert cr['reason']=='EXIT'
 files=['scripts/fs1182_native.cpp','scripts/fs1182_cp.py','scripts/m101_1175_decoder.py','scripts/np1174_native.cpp','scripts/sd1151_common.py','scripts/rt1065_screen.py','scripts/cc1071_rule.py','results/marathon100_1169_20261107/COPYCORE_PROTOCOL1169.json','results/copy_cores_1071_20261105/CERTRULE1071.json','results/free_select_1076_20261105/SCORER1076.json']
 foreign=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
 pins=[pin(p) for p in files]
 for p in ['scripts/cb1183_column.py','scripts/cb1183_sources.py','results/colbeam_1183_20261107/COLUMNCARD1183.json']:
  q=foreign/p;pins.append(dict(path=str(q),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest(),read_only=True))
 write(R/'PINS1187.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,Eye_imports=0,packet_sha256_metadata_only=PACKET_SHA,readability_rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',public_facts='933/959 framing, lengths,36forks,49mask,no doubles,83labels,shifted copied blocks; K50/1471 is exposed target',owned=['scripts/m103_1187_*','generated/m103_1187','results/marathon103_1187_20261108','notes/MARATHON103_20261108.md','notes/pending/step1187_IDEAS_ROWS.md']))
 (ROOT/'notes/MARATHON103_20261108.md').write_text('# MARATHON103 — step1187, lane2\n\nStart **2026-11-07T23:55:46Z**; deadline **2026-11-08T03:25:46Z**. All elapsed seconds count as awake. One numerical worker, one library thread,6GiB per own supervised solver child. Stages0–3 use synthetic data only; no Eye payload import before pushed FREEZE1187.\n')
 clock('stage0_complete');checkpoint('stage0 pins public books reservations and own-child preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
