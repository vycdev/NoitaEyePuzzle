"""Pin public puzzle facts and reserve fresh public books, without Eye bytes."""
from m106_1204_common import *
import urllib.request
BOOKS=[(163,'EN','panel'),(141,'EN','panel'),(2641,'EN','pilot'),(25344,'EN','gate'),(2097,'EN','gate'),(3268,'EN','calibration'),(3207,'EN','spare'),(31812,'FI','panel'),(49834,'FI','panel'),(33100,'FI','pilot'),(62953,'FI','gate'),(38979,'FI','gate'),(61343,'FI','calibration'),(60161,'FI','spare')]
def main():
 clock('stage0_start');worker_policy('stage0')
 invpath=G/'reservation_inventory.json'
 if not invpath.exists():
  files=subprocess.check_output(['git','ls-files','*RESERVATION*.json'],text=True).splitlines();files=[p for p in files if re.search(r'(?:118\d|119\d|120[0-3])(?:[^0-9]|$)',Path(p).name)];used=set()
  def gather(v,k=''):
   if isinstance(v,dict):
    for k,x in v.items():gather(x,k)
   elif isinstance(v,list):
    for x in v:gather(x,k)
   elif isinstance(v,int)and any(s in k.lower()for s in ('book','spare','used_ids','reserved_ids','excluded_ids')):used.add(v)
  for f in files:gather(read(ROOT/f))
  write(invpath,dict(files=files,used=sorted(used)))
 inv=read(invpath);assert not set(b for b,_,_ in BOOKS)&set(inv['used'])
 catalog=G/'books/finnish_catalog.html'
 if not catalog.exists():catalog.write_bytes(urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read())
 dump('RESERVATIONS1204',dict(utc=utc(),books=[dict(book=b,language=l,role=r)for b,l,r in BOOKS],metadata=[pin(ROOT/p)for p in inv['files']],excluded_books=inv['used'],seed_range=[1204000000,1204999999],round1=[1204100000,1204199999],round2=[1204200000,1204299999],pilots=[1204300000,1204399999],gates=[1204400000,1204499999],Eye_parents=[1204500000,1204599999],tail=[1204600000,1204699999],scope='All accessible committed1180-1203 reservation JSON filenames, recursive book/used_ids/reserved_ids fields including spares; disjoint books within this scope, not globally unseen books.',Eye_bytes_read=False))
 paths=['AGENTS.md','notes/JOINTFIT_20261108.md','notes/MARATHON105_20261108.md','scripts/jf1190_stage1.py','results/jointfit_1190_20261108/JOINTFIT_PROTOCOL1190.json','results/jointfit_1190_20261108/JOINTFIT1190.json','results/coldecay_1186_20261108/PROFILE_BANDS1186.json','results/marathon105_1200_20261108/DESIGNS1200.json','results/marathon105_1200_20261108/ADMISSION1200.json','scripts/ud1100_screen.py','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','scripts/m103_1187_admission.py','scripts/em1133_core.py','results/edgemask_1133_20261106/MASKSAT1133.json','scripts/cd1186_solver.cpp','scripts/rg1199_model.py','scripts/rg1199_selector.py','scripts/pm1196_baseline.cpp','scripts/pm1196_null.py','scripts/pm1196_nullnative.cpp','scripts/m105_1200_supervisor.py','scripts/m74g_1014_v3.py']
 dump('PINS1204',dict(start_utc=START.isoformat(),hard_deadline=DEADLINE.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),framed_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_lengths=L,packet_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],A27_v3_rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',inherited=[pin(ROOT/p)for p in paths],Eye_bytes_read=False,input_scope='Public summaries, named model/decoder/source/screen files and administrative reservations only. No historical answer or returned-key files.',discovery_correction='Initial filename-only rg --files inventory included results broadly; no private fixture, historical answer contents or Eye bytes were read/hashed. Subsequent reads exact named files or tracked administrative reservation filenames.'))
 out=[]
 for bid,lang,role in BOOKS:
  p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  head=raw[:a.start()];assert ('English'if lang=='EN'else'Finnish')in re.search(r'^Language:\s*(.+)',head,re.M)[1]
  bp=G/f'books/PG{bid}.body.txt';bp.write_text(raw[a.end():z.start()]);out.append(dict(book=bid,language=lang,role=role,title=re.search(r'^Title:\s*(.+)',head,re.M)[1],raw=pin(p),body=pin(bp),url=url))
 dump('SOURCES1204',dict(books=out,provenance='Project Gutenberg public-domain public text; no login. Finnish IDs first verified against the Finnish public catalogue; exact headers independently checked.',catalog=pin(G/'books/finnish_catalog.html')))
 from m106_1204_supervisor import run,sample
 for tag,command,cap,reason in [('exit',[PY,'-c','pass'],3,'EXIT'),('time',[PY,'-c','import time;time.sleep(3)'],.2,'TIME')]:
  with (G/f'logs/super_{tag}.log').open('w')as f:r=run(command,cap,R/f'RESOURCE_super_{tag}.json',stdout=f)
  assert r['reason']==reason and r['reaped']
 clock('stage0_complete');assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<900
 checkpoint('stage0 pins and fresh public EN FI reservations')
if __name__=='__main__':main()
