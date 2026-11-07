from m101_1175_common import *
import urllib.request,unicodedata

def sources():
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines();paths=[p for p in paths if len(Path(p).parts)==3 and re.match(r'(RESERVATION|SOURCES).*\.json$',Path(p).name)]
 ids=set();hashes=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('books','ids')):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
 for p in paths:
  # Only explicit administrative reservations from protected running lanes.
  if any(t in p.lower() for t in ('nameprop_1174','toffcrib_1172','np1174','tf1172')) and not Path(p).name.startswith('RESERVATION'):continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=[];attempts=[]
 for bid in range(74800,75200):
  if len(books)==8:break
  if bid in ids:continue
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>1050:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=10).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
   title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
   if lang!='English' or any(t in title.lower() for t in ('poem','verse','dictionary','catalogue','drama')):continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<20000:continue
   if hashlib.sha256(raw).hexdigest() in hashes or hashlib.sha256(norm.encode()).hexdigest() in hashes:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(books)==8,(books,attempts)
 write(R/'SOURCES1175.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1175.json',dict(books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,prior_ids=sorted(ids),plants=list(range(1175100000,1175100002)),nulls=list(range(1175150000,1175150002)),gate=list(range(1175400000,1175400004)),gate_nulls=list(range(1175450000,1175450004)),eye_parent_nulls=list(range(1175300000,1175300004)),random_start=1175600000,development_start=1175200000,before_plants=True))

def main():
 clock('stage0_start');rows=[]
 for mode,cap,mem,want in [('small',20,1024**3,'EXIT'),('large',20,1024**3,'MEMORY'),('sleep',3,1024**3,'TIME')]:
  row=child('scripts/m101_1175_dummy.py',[mode],cap,'preflight_'+mode,mem);rows.append(row);assert row['reason']==want
 write(R/'PREFLIGHT1175.json',dict(passed=True,rows=rows,copied_supervisor=pin(ROOT/'scripts/m100_1169_limit.py'),adaptation='Removed only obsolete1169priority queue; own-child libproc/wait4 and one-rerun/self fallback preserved.'))
 row=child('scripts/m101_1175_stage0.py',['sources'],600,'reserve_sources');assert row['reason']=='EXIT'
 files=['AGENTS.md','notes/IDEAS.md','data/research-map.json','scripts/m98_1158_models.py','scripts/m98_1158_stage1.py','scripts/m99_1163_admission.py','scripts/m100_1169_admission.py','scripts/m100_1169_models.py','scripts/m100_1169_measure.py','scripts/m96_1141_countgate.py','scripts/sd1151_sourcesat.py','scripts/sd1151_backtrack.py','scripts/sd1151_common.py','scripts/ud1100_screen.py','scripts/cm1164_measure.py','scripts/rt1065_controls.py','scripts/m100_1169_source.py','scripts/m97_1149_models.py','scripts/rt1065_screen.py','scripts/cc1071_rule.py','results/marathon100_1169_20261107/COPYCORE_PROTOCOL1169.json','results/marathon100_1169_20261107/COPYCORE_PILOT1169.json','results/emdec_1170_20261107/LM_FREEZE1170.json']
 files+=subprocess.check_output(['git','ls-files','results/*/KILL_TABLE*.json','results/*/PROPOSALS*.json'],text=True).splitlines()
 files=[p for p in files if not any(t in p.lower() for t in ('nameprop_1174','toffcrib_1172','np1174','tf1172'))]
 pins=[]
 for p in dict.fromkeys(files):
  if not (ROOT/p).exists():continue
  dest=G/'pinned'/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/p).read_bytes());pins.append(pin(ROOT/p))
 write(R/'PINS1175.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,numerical_workers=1,threads=1,memory_cap_bytes=6*1024**3,Eye_imports=0,owned=['scripts/m101_1175_*','generated/m101_1175','results/marathon101_1175_20261107','notes/MARATHON101_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']))
 fold();p=ROOT/'notes/IDEAS.md';s=p.read_text();marker='<!-- BEGIN_DAILY_STEP1175 -->';assert marker not in s
 s='''<!-- BEGIN_DAILY_STEP1175 -->
## Daily summary — November 7, 2026, step 1175

We are comparing new puzzle designs with the names of all symbols hidden.
Each design must pass the same structural and source tests before a decode attempt.
Eight separate public books are reserved for new practice messages.
Every returned answer must reproduce the observed symbols exactly.
The real puzzle input will stay closed until the planned access rules have been frozen and pushed.
<!-- END_DAILY_STEP1175 -->

'''+s
 #1173's completed Tier1 row is retained if already present; otherwise add one.
 if not re.search(r'\|[^\n]*EMSA[^\n]*\|',s):s+='\n| 2026-11-07 | EMSA1173 | Hard legal keys should give naming-hidden recovery | Exact controls and exposed pilot | UNCLEAR | 6/6 tiny controls; 2/2 full-key controls; 0/12 exposed recoveries, 1,589,142 moves, 0 positive-mass evaluations; gate not powered; Eye not run. [Report](EMSA_20261107.md) |\n'
 p.write_text(s)
 (ROOT/'notes/MARATHON101_20261107.md').write_text('# MARATHON101 — step1175, lane1\n\nStart **2026-11-07T13:28:56Z**; hard deadline **2026-11-07T16:58:56Z**. Every elapsed second is charged as awake time on the owner-declared nonsleeping Mac. One numerical worker, one thread and 6GiB per solver child. Stages0–4 synthetic only; Stage5 may import the public Eye packet once only after FREEZE1175 is pushed.\n\nStage0: all three supervisor preflights pass; eight public books reserved against accessible pushed administrative metadata. Protected running-lane outputs remain closed except the explicitly requested reservation metadata. Requested1172/1174handoffs are absent on origin at the initial check; check again at Stage6. The completed1173row is retained or added.\n')
 mapchecks();clock('stage0_complete');checkpoint('stage0 pins reservations monitor preflight and shared ledger check')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
