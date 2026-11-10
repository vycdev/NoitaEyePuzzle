"""Task-local pins, exact source reservation audit and engine reconstruction."""
from ag1244_common import *
import urllib.parse

def tokens(x,k='',out=None):
 if out is None:out=set()
 if isinstance(x,dict):
  for a,b in x.items():tokens(b,a,out)
 elif isinstance(x,list):
  for a in x:tokens(a,k,out)
 elif type(x)==int and 0<x<100000:out.add('PG:'+str(x))
 elif isinstance(x,str):
  for m in re.finditer(r'(?<![A-Za-z0-9])PG[: ]?(\d{1,6})(?!\d)',x,re.I):out.add('PG:'+str(int(m[1])))
  for m in re.finditer(r'gutenberg.org/(?:cache/epub/|ebooks/|files/)(\d+)',x):out.add('PG:'+str(int(m[1])))
  for m in re.finditer(r'https?://fi.wikisource.org/wiki/([^\s"<>]+)',x):out.add('WS:'+urllib.parse.unquote(m[1]).replace('_',' '))
  if x.startswith('WS:'):out.add('WS:'+urllib.parse.unquote(re.sub(r'^WS:(?:fi:)?','',x)).replace('_',' '))
 return out

def audit():
 head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines()
 target=['WS:Rautatie','WS:Hanna','PG:75729','PG:75730'];files=[];hits={x:[]for x in target};allids=set()
 for path in paths:
  if 'RESERVATIONS'not in Path(path).name.upper():continue
  raw=subprocess.check_output(['git','show',head+':'+path])
  try:x=json.loads(raw)
  except (ValueError,UnicodeDecodeError):x=raw.decode()
  ids=tokens(x);allids|=ids
  for t in target:
   if any(i==t or (t.startswith('WS:')and i.startswith((t+':',t+'/')))for i in ids):hits[t].append(path)
  files.append(dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 # The 1241 reservations explicitly set aside these four unplanted sources for
 # this owner gate. Every other pushed reservation is a collision to resolve.
 collisions={k:[p for p in v if not p.startswith('results/actjob_1241_20261110/')]for k,v in hits.items()}
 bulk=dict(commit=head,files=files,ids=sorted(allids),target_hits=hits,collisions=collisions)
 write(G/'reservation_audit.json',bulk)
 dump('RESERVATION_AUDIT1244',dict(commit=head,files=len(files),IDs=len(allids),metadata=files,target_hits=hits,collisions=collisions,bulk=pin(G/'reservation_audit.json'),includes_1242=any('1242'in p['path']for p in files),includes_1243=any('1243'in p['path']for p in files),rule='Exact whole ID tokens and same-book Wikisource chapter prefixes through every pushed RESERVATIONS file, without step-number cutoff. 1241 explicitly reserved these unplanted books for this gate.'))
 assert not any(collisions.values()),('REPLACE_GATE_BOOKS_BEFORE_PLANT',collisions)

def main():
 for d in ('books','pins','inputs','evaluator','outputs','runs','controls'):(G/d).mkdir(parents=True,exist_ok=True)
 clock('stage0_start');disk('stage0_start');audit()
 old=read(ROOT/'results/actjob_1241_20261110/SOURCES1241.json');books=[]
 for b in old['books']:
  b=dict(b);src=ROOT/b['body']['path'];assert pin(src)==b['body']
  dst=G/'books'/src.name;shutil.copyfile(src,dst);b['body']=pin(dst);books.append(b)
 dump('SOURCES1244',dict(utc=utc(),books=books,original=pin(ROOT/'results/actjob_1241_20261110/SOURCES1241.json'),training='Same four 1241 development books only. All four held-back gate books unplanted before this freeze.'))
 for rev,path in [('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','scripts/s3c1230_base_root.py'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json'),('0e4a2f714','results/cribbank2_1236_20261109/BANK1236_SP.json')]:
  (G/'pins'/Path(path).name).write_bytes(subprocess.check_output(['git','show',rev+':'+path]))
 for lang in ('EN','FI'):
  shutil.copyfile(ROOT/f'generated/aj1241/lm_{lang}.bin',G/f'lm_{lang}.bin')
  oldtable=next(x['table']for x in read(ROOT/'results/actjob_1241_20261110/LANGUAGE1241.json')['tables']if x['language']==lang)
  assert pin(G/f'lm_{lang}.bin')['sha256']==oldtable['sha256']
 for bid in (11,84):shutil.copyfile(ROOT/f'generated/aj1241/books/TRAIN{bid}.txt',G/f'books/TRAIN{bid}.txt')
 freeze=read(ROOT/'results/actjob_1241_20261110/TAIL_FREEZE_2_1241.json')
 original=next(x for x in freeze['code']if x['path'].endswith('tailfast_solver.cpp'))
 assert pin(ROOT/'scripts/ag1244_solver.cpp')['sha256']==original['sha256']
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ag1244_solver.cpp'),'-o',str(G/'fast_solver')],check=True,env=os.environ.copy(),stderr=(G/'tmp/compile.log').open('w'))
 subprocess.run([str(G/'fast_solver'),'selftest'],check=True)
 runner=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True)
 diff=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_DIFF1242.json')
 dump('PINS1244',dict(utc=utc(),start=START.isoformat(),deadline=END.isoformat(),ACTDEC='b002da3ae',S3='02816852c',parents='55d68d544',BANK1236_SP='0e4a2f714',A27v3='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',tail_freeze=pin(ROOT/'results/actjob_1241_20261110/TAIL_FREEZE_2_1241.json'),source=pin(ROOT/'scripts/ag1244_solver.cpp'),original_source=original,binary=pin(G/'fast_solver'),original_binary=freeze['solver'],binary_identical=pin(G/'fast_solver')['sha256']==freeze['solver']['sha256'],compiler=subprocess.check_output(['clang++','--version'],text=True),runner_status=runner,S3_1242_verdict=diff['verdict'],submission_rule='On gate pass only; also forbidden if a job runs or 1242 has pushed S3 DIFFERENT. The present DIFFERENT verdict requires an unsubmitted draft even on pass.',allowlist='Synthetic-only through stage2; exact named 28 known packets and4faults; public source bodies; pinned structural metadata, bank and own receipts. No Eye or parent ciphertext reads here.'))
 dump('RESERVATIONS1244',dict(utc=utc(),before_any_plant=True,seeds=[1244000000000,1244009999999],books=[dict(book=b['book'],title=b['title'],language=b['language'],role=b['role'],url=b['url'])for b in books],audit=pin(R/'RESERVATION_AUDIT1244.json'),transfer='The four unplanted held-back books reserved by1241 are consumed by this gate. The four development books may be reused only for diagnostic fresh draws.'))
 checkpoint('stage0 pins and reservations before any plant')
 print('SETUP_PUSHED',flush=True)
if __name__=='__main__':main()
