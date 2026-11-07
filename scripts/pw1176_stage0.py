from pw1176_common import *
import urllib.request,unicodedata
def sources():
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines();ids=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('book','ids')):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
 for p in paths:
  if len(Path(p).parts)!=3 or not re.match(r'(RESERVATION|SOURCES).*\.json$',Path(p).name) or any(t in p for t in ('nameprop_1174','toffcrib_1172','np1174','tf1172','phasewide_1176')):continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=[];attempts=[]
 for bid in range(75000,75400):
  if len(books)==11:break
  if bid in ids:continue
  try:
   url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
   if not lang or lang[1].strip()!='English':continue
   title=title[1].strip() if title else '?'
   if any(t in title.lower() for t in ('poem','verse','dictionary','catalogue','drama')):continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<20000:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(books)==11,(books,attempts)
 write(R/'SOURCES1176.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1176.json',dict(books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,before_plants=True,base_gate=list(range(1176400000,1176400012)),base_nulls=list(range(1176450000,1176450012)),wide_plants=[1176100000,1176100001],wide_nulls=[1176150000,1176150001],wide_gate=list(range(1176410000,1176410004)),wide_gate_nulls=list(range(1176460000,1176460004)),parent_nulls=list(range(1176300000,1176300004)),extra_parent_nulls=list(range(1176300004,1176300008)),random_start=1176600000,development=1176200000,protected_lanes='No reads, including reservation outputs.'))
def main():
 clock('stage0_start');freeze=read(ROOT/'results/marathon101_1175_20261107/DECODER_FREEZE1175.json');pins=[]
 for p in freeze['code']:
  assert pin(p['path'])==p,p; pins.append(p)
 for n in ('DECODER_FREEZE1175','FREEZE1175','OWNER_GATE1175','EYE_VERDICTS1175','EYE_IMPORT1175'):
  pins.append(pin(ROOT/f'results/marathon101_1175_20261107/{n}.json'))
 write(R/'PINS1176.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,framed_sha='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',historical_decoder_verified=True,BEATTY17_eye_reuse_only=True,owned=['scripts/pw1176_*','generated/pw1176','results/phasewide_1176_20261107','notes/PHASEWIDE_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']))
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;rows.append(r)
 write(R/'PREFLIGHT1176.json',dict(passed=True,rows=rows))
 r=child('scripts/pw1176_stage0.py',['sources'],600,'sources');assert r['reason']=='EXIT'
 fold();(ROOT/'notes/PHASEWIDE_20261107.md').write_text('# PHASEWIDE — step 1176, lane 1\n\nStart **2026-11-07T14:13:09Z**; deadline **2026-11-07T17:43:09Z**. Every elapsed second is charged as awake time on this owner-declared nonsleeping Mac. One solver worker, one library thread, 6 GiB per child; timed foreground supervision with own-child libproc memory sampling and wait4 reaping. No protected-lane output reads.\n\nStage 0: historical decoder code hashes verified; all three supervisor controls pass; eleven fresh public books reserved before plants. The original BEATTY17 Eye result will be reused without rerunning it.\n')
 clock('stage0_complete');checkpoint('stage0 frozen pins fresh reservations and supervisor preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
