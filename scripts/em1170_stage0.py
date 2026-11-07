"""Reserve public English plant and training sources; no Eye input."""
from em1170_common import *
import urllib.request,unicodedata
def sources():
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json'],text=True).splitlines()
 paths+=subprocess.check_output(['git','diff','--name-only','HEAD','origin/main','--','results/*/RESERVATIONS*.json'],text=True).splitlines();paths=sorted(set(paths))
 paths=[p for p in paths if re.search(r'/RESERVATIONS\w*\.json$',p) and re.search(r'116[0-9](?:_|/)',p)]
 ids=set();files=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if k in ('books','book_ids','used_ids','reserved_ids','candidate_ids','plant_books','training_books'):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG)(\d{2,6})',x)))
 for p in paths:
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));files.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),committed_only=True))
 write(R/'RESERVATION_AUDIT1170.json',dict(files=files,book_ids=sorted(ids),steps=list(range(1160,1170))))
 books=[];attempts=[]
 for bid in range(74800,75200):
  if bid in ids:continue
  if len(books)==12:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=8).read();txt=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',txt,re.M);lang=re.search(r'^Language:\s*(.+)$',txt,re.M)
   title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
   if lang!='English' or any(w in title.lower() for w in ('poem','verse','dictionary','catalogue','drama')):attempts.append(dict(book=bid,status='SKIP',title=title,language=lang));continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',txt,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',txt[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert len(norm)>20000
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np),role='plant' if len(books)<8 else 'LM_training'));attempts.append(dict(book=bid,status='RESERVED',title=title));print('reserved',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='SKIP',error=str(e)))
 assert len(books)==12
 write(R/'SOURCES1170.json',dict(books=books,attempts=attempts,normalization='Gutenberg body NFKD ASCII lowercase, collapse non a-z to spaces'))
 write(R/'RESERVATIONS1170.json',dict(books=[b['book'] for b in books[:8]],training_books=[b['book'] for b in books[8:]],disjoint_from_steps=list(range(1160,1170)),audit=pin(R/'RESERVATION_AUDIT1170.json'),plant_seeds=[1170100000,1170100001],null_seeds=[1170150000,1170150001],gate_seeds=list(range(1170400000,1170400004)),gate_nulls=list(range(1170450000,1170450004)),eye_parent_nulls=list(range(1170300000,1170300004)),random_base=1170600000,before_plants=True))
def fold(names):
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();rows=[]
 for name in names:
  p=ROOT/'notes/pending'/name
  if not p.exists():continue
  raw=p.read_bytes();row=pin(p);marker=f'\n\n<!-- FOLDED1170 {name} {row["sha256"]} -->\n'.encode();body+=marker+raw+b'\n';assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(row);p.unlink()
 if rows:body+=b'<!-- END_FOLDS1170 -->\n'
 ledger.write_bytes(body);old=read(R/'LEDGER_FOLD1170.json')['files'] if (R/'LEDGER_FOLD1170.json').exists() else [];write(R/'LEDGER_FOLD1170.json',dict(files=old+rows,byte_verified=True))
def main():
 clock('stage0_start');subprocess.run(['git','fetch','origin','main'],check=True)
 pre=[]
 for mode,cap,mem,expected in [('small',10,6*1024**3,'EXIT'),('large',15,1024**3,'MEMORY'),('sleep',3,6*1024**3,'TIME')]:
  row=child('scripts/m99_1163_dummy.py',[mode],cap,'preflight_'+mode,mem);assert row['reason']==expected;pre.append(row)
 write(R/'MONITOR_PREFLIGHT1170.json',dict(status='PASS',children=pre))
 m=child('scripts/em1170_stage0.py',['sources'],480,'sources');assert m['reason']=='EXIT'
 paths=['AGENTS.md','scripts/zs1167_native.cpp','scripts/zs1167_solver.py','scripts/zs1167_common.py','results/zsucc_1167_20261107/COORDINATE_SCALING1167.json','scripts/rt1065_controls.py','scripts/m96_1141_countgate.py','scripts/cm1164_limit.py','scripts/cm1164_inputs.py','scripts/m74g_1014_v3.py','scripts/fs1076_readability.py','results/commute_1164_20261107/READABILITY1164.json','generated/cm1164/lm27.npy']
 write(R/'PINS1170.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),start_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=[pin(ROOT/p) for p in paths],A27_v3_sha=read(ROOT/'results/commute_1164_20261107/READABILITY1164.json')['rule_sha256'],input_allowlist='Exact pinned code and committed reservation metadata; owned synthetic books/inputs/answers; exposed synthetic1167100000-1 and1164100000 only. Stages0-4 no Eye input; Stage5 requires pushed FREEZE1170 and passed gate. No scratch, historical Eye answers or other clone writes.'))
 fold(['step1165_IDEAS_ROWS.md','step1166_IDEAS_ROWS.md'])
 summary='''<!-- BEGIN_DAILY_STEP1170 -->
## Daily summary — November 7, 2026, step 1170

We are testing whether ordinary letter patterns help solve a puzzle based on movement around 83 positions.
The program proposes likely letters and then checks them against every rule of the puzzle.
Fresh public books provide practice messages and separate books teach the letter patterns.
The real Eye messages stay closed unless the frozen recovery test succeeds.
The completed results from steps 1165 and 1166 are now preserved in the shared record.
<!-- END_DAILY_STEP1170 -->

'''
 p=ROOT/'notes/IDEAS.md';p.write_text(summary+p.read_text())
 (ROOT/'notes/EMDEC_20261107.md').write_text('# EMDEC — step 1170, lane 1\n\nStart **2026-11-07T09:26:40Z**, hard deadline **12:56:40Z**. All wall time is charged as measured awake time on this nonsleeping Mac. One numerical worker, one library thread, supervised own children with 6 GiB maximum. Stages 0–4 are synthetic only. Eye access requires the passed recovery gate and pushed FREEZE1170.\n\nStage 0 reserves eight English plant books and four separate English LM books against committed 1160–1169 reservation metadata. Normal-exit, memory and timeout monitor preflights pass. Step1165/1166 ledger bytes are preserved exactly. Owner recovery gate is unchanged.\n')
 mapchecks();clock('stage0_complete');checkpoint('stage0 pins public reservations monitor and byte-verified ledger folds')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
