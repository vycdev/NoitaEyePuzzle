"""Synthetic-only pins, reservations, resource controls and read-only long-job status."""
from tc1177_common import *
from tc1177_run import child
import urllib.request,unicodedata

def collect(x,ids,hashes,key=''):
 if isinstance(x,dict):
  for k,v in x.items():collect(v,ids,hashes,k.lower())
 elif isinstance(x,list):
  if any(t in key for t in ('used_ids','reserved_ids','candidate_ids','book_ids','source_ids','books')):ids.update(v for v in x if isinstance(v,int))
  for v in x:collect(v,ids,hashes,key)
 elif isinstance(x,int)and key in ('book','bid','book_id','gutenberg_id'):ids.add(x)
 elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
def main():
 clock('stage0_start')
 status=subprocess.run([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True,capture_output=True)
 log=subprocess.check_output(['tail','-n','12',str(Path.home()/'eyeloop/longjob/job.log')],text=True)
 write(R/'LONGJOB1177.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status=status.stdout,stderr=status.stderr,returncode=status.returncode,tail=log,read_only=True,submitted=False))
 tests=[]
 for mode,cap,mem in [('small',20,1024**3),('large',20,1024**3),('sleep',3,1024**3)]:
  m=child('scripts/tc1177_dummy.py',[mode],'preflight_'+mode,cap,mem);expected={'small':'EXIT','large':'MEMORY','sleep':'TIME'}[mode];tests.append(dict(test=mode,expected=expected,observed=m['reason'],passed=m['reason']==expected,monitor=m))
 write(R/'PREFLIGHT1177.json',dict(rows=tests,passed=all(t['passed']for t in tests)));assert all(t['passed']for t in tests)
 draft=read(ROOT/'results/toffcrib_1172_20261107/REQUEST_DRAFT_1172_READY.json')
 pins=[]
 for p in draft['pins']:
  assert pin(ROOT/p['path'])==p,p['path'];pins.append(p)
 files=['results/marathon100_1169_20261107/OWNER_GATE1169.json','results/marathon100_1169_20261107/LADDER1169.json','results/toffcrib_1172_20261107/REQUEST_DRAFT_1172_READY.json','results/toffcrib_1172_20261107/PREFIX_PROOF1172.json','results/toffcrib_1172_20261107/PREFILTER_PROOF1172.json','scripts/m100_1169_named.py','scripts/m100_1169_models.py','scripts/m100_1169_reference.py']
 pins += [pin(ROOT/p)for p in files]
 write(R/'PINS1177.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,workers=1,threads=1,memory=6*1024**3,eye_reads=0,protected=['pw1176','phasewide_1176_*','np1174','nameprop_1174_*'],owned=['scripts/tc1177_*','generated/tc1177/','results/toffree_1177_20261107/','notes/TOFFREE_20261107.md','notes/pending/step1177_IDEAS_ROWS.md']))
 ids=set();hashes=set();inventory=[]
 metadata=subprocess.check_output(['git','ls-files','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESH*.json'],text=True).splitlines()
 metadata=[p for p in metadata if len(Path(p).parts)==3 and not any(t in p.lower()for t in ('pw1176','phasewide_1176','np1174','nameprop_1174','toffree_1177'))]
 objects=subprocess.check_output(['git','rev-list','--objects','--all','--',*metadata],text=True).splitlines();seen=set()
 for line in objects:
  if ' 'not in line:continue
  blob,path=line.split(' ',1)
  if path not in metadata or blob in seen:continue
  seen.add(blob);raw=subprocess.check_output(['git','cat-file','blob',blob])
  try:collect(json.loads(raw),ids,hashes)
  except(ValueError,TypeError):continue
  inventory.append(dict(path=path,git_blob=blob,sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_inventory.json',dict(rows=inventory,ids=sorted(ids),hashes=sorted(hashes)))
 books=[];attempts=[]
 for bid in range(72000,76000):
  if bid in ids:continue
  if len(books)==8:break
  assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<1150
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M);title=title.group(1).strip()if title else'?';lang=lang.group(1).strip()if lang else'?'
   if lang!='English':attempts.append(dict(book=bid,status='SKIP_LANGUAGE',title=title,language=lang));continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
   if not(a and z):continue
   body=s[a.end():z.start()];norm=unicodedata.normalize('NFKD',body.lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<20000:continue
   if hashlib.sha256(raw).hexdigest()in hashes or hashlib.sha256(norm.encode()).hexdigest()in hashes:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';bp=G/f'books/PG{bid}.body.txt';rp.write_bytes(raw);np.write_text(norm);bp.write_text(body)
   books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np),body=pin(bp)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
 assert len(books)==8
 write(R/'SOURCES1177.json',dict(books=books,attempts=attempts,normalization='Body only; NFKD ASCII lower a-z and spaces'))
 write(R/'RESERVATIONS1177.json',dict(books=[b['book']for b in books],book_hashes=[b['normalized']['sha256']for b in books],prior_metadata_blobs=len(inventory),inventory=pin(G/'reservation_inventory.json'),scope='All accessible committed reservation/source/fresh metadata revisions; protected1174/1176 excluded. No assurance against protected or uncommitted reservations.',seeds=dict(plants=[1177100000,1177100001],nulls=[1177150000,1177150001],gate=list(range(1177400000,1177400004)),gate_null=list(range(1177450000,1177450004)),parent_null=list(range(1177300000,1177300004)),random_start=1177600000)))
 clock('stage0_complete',books=[b['book']for b in books])
if __name__=='__main__':main()
