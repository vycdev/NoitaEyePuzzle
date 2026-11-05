import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
import urllib.request,unicodedata,shutil

def metadata(x):
 ids=set();hashes=set();fields=[]
 def walk(v,k='',trail=()):
  if isinstance(v,dict):
   for key,z in v.items():walk(z,key.lower(),trail+(k,))
  elif isinstance(v,list):
   relevant=any(any(t in key for t in ('reserv','used_ids','book','training','source_ids'))for key in trail+(k,))
   excluded=any(any(t in key for t in ('candidate','rejected','excluded','catalog'))for key in trail+(k,))
   if relevant and not excluded and all(type(z)is int for z in v):ids.update(z for z in v if 10<z<100000);fields.append(k)
   for z in v:walk(z,k,trail)
  elif type(v)is int and 10<v<100000 and (k in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id')or 'reserved'in k):ids.add(v)
  elif isinstance(v,str):
   hashes.update(re.findall(r'(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])',v))
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bpg|A27_|A30_)(\d{3,6})',v)))
 walk(x);return ids,hashes,fields

def audit(label='initial'):
 clock('stage0_freshness_'+label);ids={64477,60577,53293,70141};hashes=set();inventory=[];heads={};coverage=set();fields=[]
 for base in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  if not (base/'.git').exists():continue
  heads[str(base)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=base,text=True).strip()
  paths=subprocess.check_output(['git','ls-files','-z','results'],cwd=base,text=True).split('\0')
  allowed=[]
  for rel in paths:
   if not safe(rel)or'/generated/'in rel or not rel.endswith('.json')or len(Path(rel).parts)!=3:continue
   name=Path(rel).name
   if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',name,re.I):continue
   if not re.search('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION',name,re.I):continue
   allowed.append(rel)
  write(G/f'allowlist_{label}_{base.name}.json',dict(head=heads[str(base)],paths=allowed,filter_before_content=True))
  for rel in allowed:
   p=base/rel
   if not p.is_file():continue
   try:
    raw=p.read_bytes();x=json.loads(raw.decode('utf-8-sig'))
   except(ValueError,UnicodeError):continue
   ii,hh,ff=metadata(x);ids|=ii;hashes|=hh;fields.extend(dict(path=str(p),field=f)for f in ff)
   inventory.append(dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),book_ids=sorted(ii)))
   for n in [1004,*range(1006,1041)]:
    if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel):coverage.add(n)
 # Running1040has an uncommitted reservation receipt; owner permits read-only
 # reservation access, while every1040write remains forbidden.
 for base in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  p=base/'results/grow_prior_1040_20261105/RESERVATIONS1040.json'
  if p.is_file():
   raw=p.read_bytes();ii,hh,ff=metadata(json.loads(raw.decode('utf-8-sig')));ids|=ii;hashes|=hh;fields.extend(dict(path=str(p),field=f)for f in ff);inventory.append(dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),book_ids=sorted(ii),running_reservation_only=True));coverage.add(1040)
 write(G/f'reservation_inventory_{label}.json',dict(files=inventory,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes),fields=fields,heads=heads))
 return ids,hashes,dict(heads=heads,manifests=len(inventory),explicit_fields=len(fields),numbered_coverage=sorted(coverage),missing_numbered_metadata=sorted({1004,*range(1006,1041)}-coverage),inventory=pin(G/f'reservation_inventory_{label}.json'),protected_aliases_filtered_before_content=True)

def main():
 clock('stage0_start');pins=[]
 exact=['scripts/a30fn993_models.py','scripts/a30fn993_physical.py','scripts/a30fn993_engine.cpp','results/a30_free_naming_993_20261104/A30PORT993.md',
 'scripts/cl1030_roots.cpp','scripts/cl1030_anneal.cpp','results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json','results/cl_census_anneal_1030_20261104/CENSUS_ENTRIES1030.jsonl',
 'scripts/cl1031_portfolio.cpp','scripts/cl1031_build.py','results/cl_ladder_1031_20261104/ROOT_ALLOCATION1031.json','scripts/cl1031_sources.py',
 'scripts/rt1037_engine.cpp','scripts/rt1037_physical.py','scripts/rt1037_certificate.py','scripts/rt1023_common.py',
 'scripts/efrt959_nulls.py','results/eye_framing_redteam_959_20261103/PINS.json','scripts/cl1031_nulls.py','scripts/cl1031_null_kernel.cpp','scripts/cl1031_null_detect.cpp',
 'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json','results/language_naming_1013_20261104/MODELS1013.json',
 'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']
 for rel in exact:pins.append(pin(locate(rel)))
 receipt=read(ROOT/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json')
 menu=next(m for m in receipt['menus']if m['A']==30);mp=locate(menu['path']);assert sha(mp)==menu['sha256'];pins.append(pin(mp))
 raw=read(mp);entries=[e for e in raw['real']if e['eligible']]+raw['D1'];assert len(entries)==1480
 write(G/'menu_A30.json',dict(entries=entries,parent=pin(mp),shape=SHAPE))
 modelmeta=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')
 for a in (27,30):
  model=next(m for m in modelmeta['models']if m['A']==a);src=locate(model['path']);assert sha(src)==model['sha256'];pins.append(pin(src));shutil.copyfile(src,G/f'models/A{a}_order5.bin')
 write(R/'PINS1041.json',dict(start_utc=START.isoformat(),files=pins,menu=pin(G/'menu_A30.json'),menu_real=1280,menu_decoys=200,framing_lengths=LENGTHS,shape=SHAPE,eye_hash_from_committed_metadata=receipt['packet_sha256'],eye_read=False,alphabet=ALPH,ownership=['scripts/fcl1041_*',str(R),'notes/FINNISH_CL_EYE_20261105.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','README.md','research map build outputs'],excluded_write_namespaces=['rd1039','root_domain_1039','ROOT_DOMAIN_EYE','gp1040','grow_prior_1040','GROW_PRIOR']))
 ids,hashes,summary=audit();listing=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read();(G/'books/fi_catalog.html').write_bytes(listing)
 candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))));random.Random(1041000000).shuffle(candidates);chosen=[];rejected=[]
 for bid in candidates:
  if bid in ids:continue
  clock('stage0_source',candidate=bid)
  try:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';data=urllib.request.urlopen(url,timeout=20).read();raw=data.decode('utf-8-sig')
   st=re.search(r'\*\*\* START OF .*?\*\*\*',raw);en=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
   assert st and en and lang and lang[1].strip()=='Finnish','header/language'
   body=unicodedata.normalize('NFC',raw[st.end():en.start()].lower());norm=''.join(c for c in body if c in ALPH);assert len(norm)>100000,'short'
   hh={hashlib.sha256(z).hexdigest()for z in [data,norm.encode(),' '.join(re.sub('[^'+ALPH[:-1]+']+',' ',body).split()).encode()]};assert not hh&hashes,'hash collision'
   (G/f'books/pg{bid}.txt').write_bytes(data);(G/f'books/A30_{bid}.txt').write_text(norm)
   chosen.append(dict(book=bid,A=30,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw=pin(G/f'books/pg{bid}.txt'),normalized=pin(G/f'books/A30_{bid}.txt'),collapsed_sha256=hashlib.sha256(' '.join(re.sub('[^'+ALPH[:-1]+']+',' ',body).split()).encode()).hexdigest(),role='exposed_pilot'if len(chosen)<2 else'fresh_gate_only'))
   ids.add(bid);hashes|=hh
  except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
  if len(chosen)==6:break
 assert len(chosen)==6,'PUBLIC_FINNISH_SOURCES_UNAVAILABLE'
 write(R/'RESERVATIONS1041.json',dict(status='PASS',audit=summary,reserved_ids=[b['book']for b in chosen],pilot_books=chosen[:2],gate_books=chosen[2:],used_ids=[],rejected=rejected,source_law='unchanged1031verbatim equality-chain windows; seams disclosed;36forks18copies',seeds='1041xxxxxx',plants_generated=0,explicit_excluded_ids=[64477,60577,53293,70141],raw_normalized_collapsed_hashes_disjoint=True))
 clock('stage0_complete',books=[b['book']for b in chosen])
if __name__=='__main__':main()
