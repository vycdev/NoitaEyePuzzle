from af1161_common import *
import urllib.request,unicodedata
clock('stage0_start')
paths=['scripts/m98_1158_'+s for s in ['models.py','common.py','sourcesat.py','nat.py','nulls.py','readability.py','stage3.py','stage4.py']]+['scripts/m96_1141_countgate.py','scripts/tc1154_conditioning.py','scripts/sd1151_sourcesat.py','scripts/sd1151_metrics.cpp','scripts/cy1135_measure.py','scripts/rt1065_native.cpp','scripts/m86_1084_nulls.py','scripts/m97_1149_models.py','scripts/affine_algebra_probe.py','scripts/affine_action_probe.py','notes/AFFINE_ACTION.md','notes/AFFINE_ACTION_VERIFY.md','notes/AFFINE_ALGEBRA.md']
pins=[]
for s in paths:
 p=ROOT/s;dst=G/'pinned'/s;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(p.read_bytes());pins.append(pin(p))
# Safe committed administrative metadata only. Protected task namespaces excluded.
ids=set();hashes=set();records=[];seen=set()
def walk(x,k=''):
 if isinstance(x,dict):
  for a,b in x.items():walk(b,a.lower())
 elif isinstance(x,list):
  if any(v in k for v in ('book','used_ids','reserved_ids','source_ids','candidate_ids','prior_ids','retired_used')):ids.update(int(v) for v in x if str(v).isdigit())
  for b in x:walk(b,k)
 elif isinstance(x,int) and k in ('book','bid','book_id','gutenberg_id','pg_id','ebook_id'):ids.add(x)
 elif isinstance(x,str):
  ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_|A30_)(\d{2,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
for lane in range(1,16):
 root=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
 if not (root/'.git').exists():continue
 files=subprocess.check_output(['git','ls-files','--','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],cwd=root,text=True).splitlines()
 files=[s for s in files if len(Path(s).parts)==3 and not any(v in s.lower() for v in ('tc1159','tcdec3_1159','pb1160','pbank2_1160','long','queue','affname_1161'))]
 for s in files:
  raw=subprocess.check_output(['git','show','HEAD:'+s],cwd=root);h=hashlib.sha256(raw).hexdigest()
  if h in seen:continue
  seen.add(h)
  try:walk(json.loads(raw))
  except ValueError:continue
  records.append(dict(lane=lane,path=s,sha256=h))
write(G/'reservation_inventory.json',dict(records=records,ids=sorted(ids),hashes=sorted(hashes)))
candidates=[i for i in range(75500,77000) if i not in ids][:40]
res=dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),reserved_ids=candidates,used_ids=[],seeds=dict(plants=list(range(1161100000,1161100004)),nulls=list(range(1161150000,1161150004)),gate=list(range(1161400000,1161400004)),gate_nulls=list(range(1161450000,1161450004)),eye_parent=list(range(1161300000,1161300004))),inventory=pin(G/'reservation_inventory.json'),safe_metadata_blobs=len(records),freshness_limit='Protected tc1159/tcdec3_1159/pb1160/pbank2_1160 and long-job namespaces are never read, including their reservations. Other accessible committed safe administrative metadata checked; no freshness assurance against inaccessible or protected reservations.')
write(R/'RESERVATIONS1161.json',res)
books=[];attempts=[]
for bid in candidates:
 if len(books)==6:break
 try:
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=10).read();s=raw.decode('utf-8-sig')
  title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
  title=title.group(1).strip() if title else '?';lang=lang.group(1).strip() if lang else '?'
  if lang!='English':attempts.append(dict(book=bid,skip=lang));continue
  a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
  body=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();body=re.sub('[^a-z]+',' ',body).strip()
  if len(body)<20000:continue
  assert hashlib.sha256(raw).hexdigest() not in hashes and hashlib.sha256(body.encode()).hexdigest() not in hashes
  rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(body)
  books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
 except Exception as e:attempts.append(dict(book=bid,error=str(e)))
res['used_ids']=[b['book'] for b in books];res['roles']=dict(pilot=res['used_ids'][:2],gate=res['used_ids'][2:6]);write(R/'RESERVATIONS1161.json',res)
write(R/'SOURCES1161.json',dict(books=books,attempts=attempts));write(R/'PINS1161.json',dict(files=pins,start=START.isoformat(),deadline=DEADLINE.isoformat(),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',Eye_imports=0))
(ROOT/'notes/AFFNAME_20261107.md').write_text('# AFFNAME step 1161\n\nStart 2026-11-07T02:30:45Z; deadline 06:00:45Z. Every elapsed second is charged awake. Stages 0–3 use synthetic inputs only. Unknown global glyph naming extends the fixed-naming models from step 1158.\n\nOwned files: scripts/af1161_*, generated/af1161/, results/affname_1161_20261107/, this report and notes/pending/step1161_IDEAS_ROWS.md. Protected inputs and shared ledgers are untouched.\n')
clock('stage0_complete',books=res['used_ids']);checkpoint('stage0 pins reservations and fresh public books')
