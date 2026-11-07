from em1173_common import *
import urllib.request,unicodedata

def fold():
 body=(ROOT/'notes/IDEAS.md').read_bytes();rows=read(R/'LEDGER_FOLD1173.json')['files'] if (R/'LEDGER_FOLD1173.json').exists() else []
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();info=pin(p);marker=f'\n\n<!-- FOLDED1173 {p.name} {info["sha256"]} -->\n'.encode();body+=marker+raw+b'\n';assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(info);p.unlink()
 (ROOT/'notes/IDEAS.md').write_bytes(body);write(R/'LEDGER_FOLD1173.json',dict(files=rows,byte_verified=True))

def sources():
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json'],text=True).splitlines();ids=set();aud=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if k in ('books','book_ids','used_ids','reserved_ids','candidate_ids','plant_books','training_books'):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG)(\d{2,6})',x)))
 for p in paths:
  raw=(ROOT/p).read_bytes();collect(json.loads(raw));aud.append(pin(ROOT/p))
 books=[];attempts=[]
 for bid in range(75200,75600):
  if len(books)==8:break
  if bid in ids:continue
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=8).read();txt=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',txt,re.M);lang=re.search(r'^Language:\s*(.+)$',txt,re.M);title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
   if lang!='English' or any(w in title.lower() for w in ('poem','verse','dictionary','catalogue','drama')):continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',txt,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',txt[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert len(norm)>20000
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np),role='plant'));print('reserved',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(books)==8
 write(R/'SOURCES1173.json',dict(books=books,attempts=attempts));write(R/'RESERVATION_AUDIT1173.json',dict(files=aud,previous_book_ids=sorted(ids)))
 write(R/'RESERVATIONS1173.json',dict(books=[b['book'] for b in books],plant_seeds=[1173100000,1173100001],null_seeds=[1173150000,1173150001],gate_seeds=list(range(1173400000,1173400004)),gate_nulls=list(range(1173450000,1173450004)),training='Unchanged1170LM',before_any_fresh_plants=True))

def main():
 clock('stage0_start');subprocess.run(['git','fetch','origin','main'],check=True);pre=[]
 for mode,cap,mem,want in [('small',10,6*1024**3,'EXIT'),('large',15,1024**3,'MEMORY'),('sleep',3,6*1024**3,'TIME')]:
  row=child('scripts/m99_1163_dummy.py',[mode],cap,'preflight_'+mode,mem);assert row['reason']==want;pre.append(row)
 write(R/'MONITOR_PREFLIGHT1173.json',dict(status='PASS',children=pre))
 m=child('scripts/em1173_stage0.py',['sources'],450,'sources');assert m['reason']=='EXIT'
 old=read(ROOT/'results/emdec_1170_20261107/LM_FREEZE1170.json');assert pin(ROOT/old['table']['path'])['sha256']==old['table']['sha256']
 (G/'lm.npz').write_bytes((ROOT/old['table']['path']).read_bytes());(G/'certifier').write_bytes((ROOT/'generated/em1170/certifier').read_bytes());(G/'certifier').chmod(0o755)
 paths=['AGENTS.md','scripts/zs1167_native.cpp','scripts/zs1167_solver.py','scripts/em1170_cert.cpp','scripts/em1170_hmm.py','scripts/em1170_inputs.py','scripts/rt1065_controls.py','scripts/cm1164_inputs.py','scripts/em1170_score.py','results/emdec_1170_20261107/LM_FREEZE1170.json','results/emdec_1170_20261107/LM_NUMERICAL_AMENDMENT1170.json','results/commute_1164_20261107/READABILITY1164.json','generated/em1170/certifier']
 write(R/'PINS1173.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=[pin(ROOT/p) for p in paths],LM_table=pin(G/'lm.npz'),certifier=pin(G/'certifier'),A27_v3_report_only='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',restart='Loop restarted at12:23:59Z with no lost work; original start12:23:17Z and deadline retained.',allowlist='Pinned code/metadata, owned public sources and synthetic packets; exposed1170100000-1 and1167100000-1 only. No Eye until passed gate Stage4.'))
 fold();p=ROOT/'notes/IDEAS.md';p.write_text('''<!-- BEGIN_DAILY_STEP1173 -->
## Daily summary — November 7, 2026, step 1173

We are testing direct guesses of legal puzzle rules instead of averaging several rules together.
Known opening letters give exact equations for the starting guesses.
Separate public books are reserved for fresh practice tests.
Every proposed answer must reproduce all nine messages before it counts.
The real Eye messages stay closed unless the required recovery test passes.
<!-- END_DAILY_STEP1173 -->

'''+p.read_text())
 (ROOT/'notes/EMSA_20261107.md').write_text('# EMSA — step1173, lane1\n\nStart **2026-11-07T12:23:17Z**; original hard deadline **15:53:17Z**. The loop restart retained this budget. All elapsed time is charged as awake time on the nonsleeping Mac. One numerical worker and one library thread, 6GiB own-child libproc supervision. Synthetic only until Stage4 and only after a passed owner gate.\n\nStage0: unchanged1170LM, encrypter, source generator and exact1167/1170soft-order certifier pinned; eight disjoint public plant books reserved; normal, memory and timeout dummy preflights pass. Completed pending ledger payloads folded byte-for-byte. No Eye access.\n')
 mapchecks();clock('stage0_complete');checkpoint('stage0 pins public reservations supervisor and ledger folds')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
