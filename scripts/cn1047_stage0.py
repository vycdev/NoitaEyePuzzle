from cn1047_common import *
import shutil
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
  elif type(v)is int and 10<v<100000 and(k in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id')or'reserved'in k):ids.add(v)
  elif isinstance(v,str):
   hashes.update(re.findall(r'(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])',v));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bpg|A27_|A30_)(\d{3,6})',v)))
 walk(x);return ids,hashes,fields
def audit():
 ids={56900,56902,56903,56904,56602,56603,56605,56608,57210,57211,57212,57215};hashes=set();files=[];fields=[];coverage=set();heads={}
 for b in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  if not(b/'.git').exists():continue
  heads[str(b)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=b,text=True).strip()
  paths=subprocess.check_output(['git','ls-files','-z','results'],cwd=b,text=True).split('\0')
  candidates=[p for p in paths if safe(p)and p.endswith('.json')and'/generated/'not in p and len(Path(p).parts)==3 and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',Path(p).name,re.I)]
  allowed={p for p in candidates if re.search('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION',Path(p).name,re.I)}
  # Explicit used_ids/books fields catch receipts with an unexpected filename.
  for k in range(0,len(candidates),300):
   r=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"books"','--',*candidates[k:k+300]],cwd=b,text=True,capture_output=True);assert r.returncode in (0,1);allowed.update(r.stdout.splitlines())
  write(G/f'freshness_allowlist_{b.name}.json',dict(head=heads[str(b)],paths=sorted(allowed),protected_filter_before_content=True))
  for rel in sorted(allowed):
   assert safe(rel);p=b/rel
   if not p.is_file():continue
   try:raw=p.read_bytes();x=json.loads(raw.decode('utf-8-sig'))
   except(ValueError,UnicodeError):continue
   ii,hh,ff=metadata(x);ids|=ii;hashes|=hh;fields.extend(dict(path=str(p),field=f)for f in ff);files.append(dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),book_ids=sorted(ii)))
   for n in [1004,*range(1006,1047)]:
    if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel):coverage.add(n)
 write(G/'freshness_inventory.json',dict(files=files,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes),fields=fields,heads=heads))
 assert 1046 in coverage,'RESERVATIONS1046 absent'
 chosen=[i for i in range(57900,58100)if i not in ids][:4]
 write(R/'RESERVATIONS1047.json',dict(status='AUDITED_CANDIDATES_ONLY_NO_GATE_ADMITTED',audit=dict(heads=heads,manifests=len(files),explicit_fields=len(fields),coverage=sorted(coverage),missing=sorted({1004,*range(1006,1047)}-coverage),inventory=pin(G/'freshness_inventory.json')),reserved_ids=chosen,books=[],used_ids=[],plants_generated=0,source_language_and_hash_verification_required_before_gate=True,explicit_owner_exclusions=[56900,56902,56903,56904,56602,56603,56605,56608,57210,57211,57212,57215],all_prior_Finnish_and_1042_books_excluded_via_union=True,seeds='1047xxxxxx',eye_null_seeds='1047900000+4j+i',protected_aliases_filtered_before_content=True))
 return len(files),chosen
def main():
 clock('stage0_start');pins=[]
 rels=['scripts/cl1031_portfolio.cpp','results/cl_ladder_1031_20261104/ROOT_ALLOCATION1031.json','scripts/cl1030_anneal.cpp','scripts/cl1035_portfolio.cpp','results/cl_short_1035_20261104/REPAIR_BUILD1035.json','results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json','results/cl_short_1035_20261104/TRUE_ROOTS_16_1035.json','results/cl_short_1035_20261104/TRUE_ROOTS_TARGET1035.json','results/cl_short_1035_20261104/LADDER_OUTPUT_SEAL1035.json','scripts/rt1037_engine.cpp','scripts/rt1037_physical.py','scripts/rt1037_certificate.py','scripts/tq1011_certificate.py','scripts/tq1011_validation.py','scripts/fcl1041_portfolio.cpp','scripts/fcl1041_physical.py','results/finnish_cl_1041_20261105/GATE_ANATOMY1041.json','results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json','results/finnish_cl_1041_20261105/GATE_OUTPUT_SEAL1041.json','results/language_naming_1013_20261104/MODELS1013.json','scripts/efrt959_nulls.py','results/eye_framing_redteam_959_20261103/PINS.json','scripts/cl1031_nulls.py','scripts/cl1031_null_kernel.cpp','scripts/cl1031_null_detect.cpp','results/cl_short_1035_20261104/SCOPE_AUDIT1035.json','notes/CL_PORTFOLIO_LADDER_20261104.md','notes/CL_SHORT_CRIBS_20261104.md','notes/CL_REDTEAM_20261104.md','notes/FINNISH_CL_EYE_20261105.md']
 for rel in rels:pins.append(pin(locate(rel)))
 for rel in ['results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json','results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json','results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json']:
  meta=read(locate(rel));pins.append(pin(locate(rel)))
  for c in meta['calls']:
   for label in ('packet','answer'):
    if label not in c:continue
    x=c[label];p=locate(x['path']if isinstance(x,dict)else x)
    if isinstance(x,dict):assert sha(p)==x['sha256']
    pins.append(pin(p))
 for rel in ['results/cl_short_1035_20261104/LADDER_OUTPUT_SEAL1035.json','results/finnish_cl_1041_20261105/GATE_OUTPUT_SEAL1041.json']:
  for x in read(locate(rel))['outputs']:
   p=locate(x['path']);assert sha(p)==x['sha256'];pins.append(pin(p))
 models=read(locate('results/language_naming_1013_20261104/MODELS1013.json'))
 for a in (27,30):
  x=next(m for m in models['models']if m['A']==a);p=locate(x['path']);assert sha(p)==x['sha256'];pins.append(pin(p));shutil.copyfile(p,G/f'models/A{a}_order5.bin')
 p=locate('results/cl_language_1027_20261104/generated/dev0_packet.json');pins.append(pin(p));shutil.copyfile(p,G/'witness_packet.json')
 write(R/'PINS1047.json',dict(start_utc=START.isoformat(),files=list({x['path']:x for x in pins}.values()),synthetic_only=True,no_Eye_read_hash_fit=True,workers=1,owned_paths=['scripts/cn1047_*',str(R),'notes/CL_NAMING_20261105.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map build outputs']))
 count,chosen=audit();clock('stage0_complete',pins=len(pins),freshness_manifests=count,reserved_candidates=chosen)
if __name__=='__main__':main()
