"""Exact-path pins and public-source reservations; no Eye content is decoded."""
from cj1218_common import *
import urllib.request

def active_ids(x):
 out=set()
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ('book','book_id','pg') and isinstance(v,(int,str)):out.add(str(v))
   if k in ('metadata','pins','excluded_books','used_books','prior_reservations','history','required_steps','audit','rows','prior','previous','audited','source_audit'):continue
   if k in ('selected','books','reserved_books') and isinstance(v,list):out.update(str(z) for z in v if isinstance(z,(int,str)))
   out.update(active_ids(v))
 elif isinstance(x,list):
  for v in x:out.update(active_ids(v))
 return out

def main():
 guard('stage0_begin')
 f=read(ROOT/'results/marathon104_1193_20261108/FREEZE1193.json')
 p=read(ROOT/'results/marathon104_1193_20261108/PINS1193.json')
 expected=[f[k] for k in ('bank','decoys','engine','owner_gate')]+f['ranked_banks']+p['engine_source']+p['prior'][:4]+f['code']+f['null_sources']
 checks=[]
 for e in expected:
  a=pin(e['path']);assert a['sha256']==e['sha256'],e['path'];checks.append(a|dict(match=True))
 # Digest only: never parse, display, copy or fit the cached Eye packet in this step.
 a=pin(f['packet_path']);assert a['sha256']==SHA
 rule=ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'
 if not rule.exists():
  text=(ROOT/'scripts/m74g_1014_v3.py').read_text();print(text[:2200])
  raise RuntimeError('locate exact A27v3 rule path before pinning')
 assert pin(rule)['sha256']==RULE
 write(R/'PINS1218.json',dict(status='PASS',pins=checks,freeze1193=pin(ROOT/'results/marathon104_1193_20261108/FREEZE1193.json'),readability=pin(rule),Eye_packet_digest_only=a,Eye_content_opened=False,APFS_copy='Owner runner longjob_runner.sh line73: cp -cR source clone; no duplicate bulk allocation up front.',longjob_contract=pin_external(Path('/Users/vycdev/eyeloop/LONGJOB.md'))))
 files=subprocess.check_output(['git','ls-files','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 files=[s for s in files if any(re.search(rf'(?:RESERVATION[^/]*|SOURCES[^/]*){i}(?:[^0-9][^/]*)?\.json$',Path(s).name) or (re.search(rf'_{i}_',s) and Path(s).name.startswith(('RESERVATION','SOURCES'))) for i in range(1204,1218))]
 used=set();meta=[]
 for s in files:
  ids=active_ids(read(ROOT/s));used.update(ids);meta.append(pin(s)|dict(active_books=sorted(ids)))
 # Public catalogue gives a deterministic replacement order if the first choice is reserved.
 cp=G/'books/finnish_catalogue.html'
 cp.write_bytes(urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=45).read())
 candidates=list(dict.fromkeys(re.findall(r'/ebooks/(\d+)',cp.read_text())))
 en=next(x for x in (407,209,409,408,523,534) if str(x) not in used)
 fi=next(int(x) for x in candidates if x not in used)
 books=[dict(book=en,language='EN'),dict(book=fi,language='FI')]
 write(R/'RESERVATIONS1218.json',dict(books=books,seed_range=[1218000000,1218999999],plants=list(range(1218500000,1218500004)),decoys_start=1218550000,parent_nulls=list(range(1218300000,1218300008)),metadata=meta,scope='Exact accessible committed1204-1217 reservation/source metadata; nested BASEPRE files included; inherited excluded/history inventories do not count as active source use.',catalogue=pin(cp),catalogue_url='https://www.gutenberg.org/browse/languages/fi',selection='First unreserved EN in fixed candidates; first unreserved FI in catalogue order, language header and minimum10000bodycharacters only, before any plant.'))
 sources=[]
 for b in books:
  bid=b['book'];url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rawp=G/f'books/PG{bid}.raw.txt';rawp.write_bytes(urllib.request.urlopen(url,timeout=45).read());raw=rawp.read_text(encoding='utf-8-sig');a0=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a0 and z
  head=raw[:a0.start()];lang=re.search(r'^Language:\s*(.+)',head,re.M);assert lang and ('English' if b['language']=='EN' else 'Finnish') in lang[1],(bid,lang)
  body=G/f'books/PG{bid}.body.txt';body.write_text(raw[a0.end():z.start()]);assert body.stat().st_size>10000
  sources.append(b|dict(title=re.search(r'^Title:\s*(.+)',head,re.M)[1],url=url,raw=pin(rawp),body=pin(body)))
 write(R/'SOURCES1218.json',dict(books=sources,source_law='Literal1193 power source: segmented natural word-boundary suffixes, opening tree, mask and copied cores; true first12perbody and paired tree-segment shuffle. No language/key selection.'))
 write(R/'ENVIRONMENT1218.json',dict(start=START.isoformat(),hard_deadline=DEADLINE.isoformat(),closeout_reserve=1200,awake_clock='UTC elapsed on owner-declared nonsleeping Mac',worker_max_before_request=2,worker_max_after_request=1,threads_per_child=1,memory_cap_bytes=6*1024**3,disk_floor_bytes=5*1024**3,owned_paths=['scripts/cj1218_*','generated/cj1218/','results/cribjob_1218_20261109/','notes/CRIBJOB_20261109.md','notes/pending/step1218_IDEAS_ROWS.md','results/longjob/generated/REQUEST.json'],input_scope='Exact named1186/1193public scripts, freezes and banks;1204-1217administrative reservations;finishedBASEPREverdict/resource files only;cachedEyeSHAonly;freshpublicbooks. Initial filename-only discovery under results was broader than the exact-path rule; no private content was searched, opened or hashed. All subsequent content reads exact allowlisted files.'))
 (ROOT/'notes/CRIBJOB_20261109.md').write_text('# CRIBJOB — step1218, lane3\n\nStarted '+START.isoformat()+'. Stage0 pins and fresh source reservations pass. Eye packet was SHA-verified only; no contents parsed or fitted.\n')
 clock('stage0_complete');checkpoint('stage0 frozen pins and disjoint public source reservations')

def pin_external(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':main()
