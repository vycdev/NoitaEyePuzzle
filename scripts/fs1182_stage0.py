from fs1182_common import *
import urllib.request,unicodedata
from concurrent.futures import ThreadPoolExecutor

def main():
 clock('stage0_start')
 source=ROOT/'generated/m102_1181/pinned/finite_tables.json';expected=read(ROOT/'results/marathon102_1181_20261107/TRANSITION_TABLES1181.json')['pin']
 if not source.exists():
  from fs1182_regenerate import regenerate
  source=regenerate()
 actual=pin(source);assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes'])
 (G/'pinned/finite_tables.json').write_bytes(source.read_bytes())
 pins=['results/marathon102_1181_20261107/'+p+'.json' for p in ('PROPOSALS_FINAL1181','DECODER_FREEZE1181','CONTROLS1181','TRANSITION_TABLES1181')]+['scripts/m102_1181_models.py','scripts/m102_1181_decode.py','scripts/np1174_native.cpp','scripts/m101_1175_decoder.py','scripts/m102_1181_limit.py','scripts/sd1151_common.py']
 write(R/'PINS1182.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=[pin(p) for p in pins],tables=pin(G/'pinned/finite_tables.json'),packet_sha256_metadata_only=PACKET_SHA,Eye_imports=0,owned=['scripts/fs1182_*','generated/fs1182/','results/flexsolve_1182_20261107/','notes/FLEXSOLVE_20261107.md','notes/pending/step1182_IDEAS_ROWS.md']))
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines();paths=[p for p in paths if re.fullmatch(r'(?:RESERVATIONS?|RESERVE)[_0-9A-Za-z-]*\.json',Path(p).name,re.I)];ids=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('books','ids')):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
 for p in paths:
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 bids=[x for x in range(75200,75800) if x not in ids][:4]
 write(R/'RESERVATIONS1182.json',dict(books=bids,prior_metadata=audit,plants=[1182100000,1182149999],nulls=[1182150000,1182199999],gate_plants=[1182400000,1182449999],gate_nulls=[1182450000,1182499999],random=[1182600000,1182699999],parent_nulls=[1182300000,1182349999],before_generation=True,selector='Explicit reservation/reserve basenames only.'))
 jobs=[('small',20,1024**3,'EXIT'),('large',20,1024**3,'MEMORY'),('sleep',3,1024**3,'TIME')]
 def pre(j):
  mode,cap,mem,want=j;r=child('scripts/fs1182_dummy.py',[mode],cap,'preflight_'+mode,mem);assert r['reason']==want;return r
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(pre,jobs))
 write(R/'PREFLIGHT1182.json',dict(passed=True,rows=rows,workers=2,library_threads=1,memory_cap=6*1024**3))
 (ROOT/'notes/FLEXSOLVE_20261107.md').write_text('# FLEXSOLVE — step1182, lane2\n\nStart 2026-11-07T19:10:03Z. Hard deadline 22:40:03Z; all elapsed seconds count as awake. Two numerical workers, one library thread each, 6 GiB per child, own-PID libproc supervision. Stage0 pins the unchanged1181 finite tables and administrative reservations; packet SHA is metadata only. Eye input remains closed until FREEZE1182.\n')
 clock('stage0_complete');checkpoint('stage0 frozen table pins reservations and two-worker resource preflight')
if __name__=='__main__':main()
