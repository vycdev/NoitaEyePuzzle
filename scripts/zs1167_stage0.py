"""Stage zero: committed reservation metadata, public books, no Eye import."""
from zs1167_common import *
import urllib.request,unicodedata

def main():
 clock('stage0_start');pre=[]
 for mode,cap,mem,expected in [('small',10,6*1024**3,'EXIT'),('large',15,1024**3,'MEMORY'),('sleep',3,6*1024**3,'TIME')]:
  row=child('scripts/m99_1163_dummy.py',[mode],cap,'preflight_'+mode,mem);assert row['reason']==expected;pre.append(row)
 write(R/'MONITOR_PREFLIGHT1167.json',dict(status='PASS',children=pre))
 paths=subprocess.check_output(['git','ls-files','results/*/RESERVATIONS*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if re.search(r'116[0-6](?:_|/)',p)]
 ids=set();files=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if k in ('books','book_ids','used_ids','reserved_ids','candidate_ids'):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG)(\d{2,6})',x)))
 for p in paths:
  raw=subprocess.check_output(['git','show','HEAD:'+p]);collect(json.loads(raw));files.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),committed_only=True))
 write(R/'RESERVATION_AUDIT1167.json',dict(files=files,book_ids=sorted(ids),checked_steps=list(range(1160,1167)),read_only=True))
 books=[];attempts=[]
 for bid in range(74000,74900):
  if bid in ids:continue
  if len(books)==8:break
  assert clock('source_attempt',book=bid)<1100
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=8).read();txt=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',txt,re.M);lang=re.search(r'^Language:\s*(.+)$',txt,re.M)
   title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
   if lang!='English' or any(w in title.lower() for w in ('poem','verse','dictionary','catalogue','drama')):attempts.append(dict(book=bid,status='SKIP',title=title,language=lang));continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',txt,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',txt[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert len(norm)>20000
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)));attempts.append(dict(book=bid,status='RESERVED',title=title))
  except Exception as e:attempts.append(dict(book=bid,status='SKIP',error=str(e)))
 assert len(books)==8
 write(R/'SOURCES1167.json',dict(books=books,attempts=attempts,normalization='Gutenberg body NFKD ASCII lowercase, collapse non a-z to spaces'))
 write(R/'RESERVATIONS1167.json',dict(books=[b['book'] for b in books],disjoint_from_steps=list(range(1160,1167)),audit=pin(R/'RESERVATION_AUDIT1167.json'),plant_seeds=[1167100000,1167100001],null_seeds=[1167150000,1167150001],gate_seeds=list(range(1167400000,1167400004)),gate_nulls=list(range(1167450000,1167450004)),eye_parent_nulls=list(range(1167300000,1167300004)),random_base=1167600000,before_plants=True))
 pins=['AGENTS.md','scripts/cm1164_z83.py','scripts/cm1164_z83_v2.py','scripts/cm1164_inputs.py','scripts/cm1164_count.py','scripts/cm1164_controls.py','scripts/rt1065_controls.py','scripts/cm1164_limit.py','scripts/af1162_limit.py','scripts/m96_1141_countgate.py','scripts/sd1151_common.py','scripts/cc1071_rule.py','results/copy_cores_1071_20261105/CERTRULE1071.json','results/commute_1164_20261107/COUNTGATE1164.json','results/commute_1164_20261107/REFLECTION_EQUIVALENCE1164.json','results/commute_1164_20261107/READABILITY1164.json','generated/cm1164/lm27.npy','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py']
 write(R/'PINS1167.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=[pin(ROOT/p) for p in pins],start_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),eye_hash_metadata_only=PACKET_SHA,input_rule='Stages0-3 synthetic only. Stage4 one exact public packet after FREEZE1167 pushed. Exact upstream code/metadata/own synthetic outputs only; no scratch or historical Eye answer.'))
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();fold=[]
 for name in ('step1160_IDEAS_ROWS.md','step1162_IDEAS_ROWS.md'):
  p=ROOT/'notes/pending'/name
  if p.exists():
   raw=p.read_bytes();row=pin(p);body+=f'\n\n<!-- FOLDED1167 {name} {row["sha256"]} -->\n'.encode()+raw+b'\n';fold.append(row);p.unlink()
 ledger.write_bytes(body);write(R/'LEDGER_FOLD1167.json',dict(files=fold,exact_payloads_preserved=True,do_not_fold_running=[1165,1166]))
 summary='''<!-- BEGIN_DAILY_STEP1167 -->
## Daily summary — November 7, 2026, step 1167

We are testing a faster search for puzzle rules based on movement around a ring of 83 symbols.
The new search reuses one successor choice whenever the same letter returns.
We will check complete small puzzles and fresh practice messages before drawing conclusions.
The real Eye messages will remain unopened until a separate written plan is saved and pushed.
The earlier results from steps 1160 and 1162 have been added to the shared record.
<!-- END_DAILY_STEP1167 -->

'''
 ledger.write_text(summary+ledger.read_text())
 (ROOT/'notes/ZSUCC_20261107.md').write_text('# ZSUCC — step 1167, lane 1\n\nStart **2026-11-07T06:03:47Z**; hard deadline **09:33:47Z**. Every elapsed second is charged as awake time on the nonsleeping Mac. One numerical worker and one library thread; slow calls are supervised own children, 6 GiB maximum, with wait4 reaping. Stages 0–3 are synthetic only; Stage 4 is separately frozen and pushed before the sole Eye import. Owner recovery gate unchanged.\n\nStage 0: memory, time, and normal-exit monitor preflights pass. Eight fresh public books reserved against committed 1160–1166 metadata. Requested 1160/1162 ledger payloads preserved exactly and folded; running 1165/1166 rows untouched.\n')
 mapchecks();clock('stage0_complete');checkpoint('stage0 pins reservations monitor and requested ledger folds')
if __name__=='__main__':main()
