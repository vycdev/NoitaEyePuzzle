from as1051_common import *
def main():
 clock('stage0_start');files=[]
 rels=['scripts/hy1019_engine.cpp','scripts/hy1019_develop.py','scripts/hy1019_actions.py','scripts/hy1019_physical.py','scripts/hy1019_certificate.py','results/hybrid_naming_1019_20261104/HYBRID1019.json','results/hybrid_naming_1019_20261104/GATE_A27.json','results/hybrid_naming_1019_20261104/EYE_A27.json','results/hybrid_naming_1019_20261104/REQUEST_DRAFT_1019.json','results/hybrid_naming_1019_20261104/BUILD1019.json','scripts/cn1047_algorithms.inc','scripts/cn1047_build.py','results/cl_naming_1047_20261105/PILOT1047.json','scripts/rp1048_predict.cpp','scripts/rp1048_common.py','scripts/rp1048_pilot.py','results/root_prior_1048_20261105/PILOT_RANKS1048.json','results/root_prior_1048_20261105/LETTER_MODELS1048.json','results/root_prior_1048_20261105/BUILD1048.json','scripts/gp1040_plants.py','scripts/gp1040_sources.py','results/grow_prior_1040_20261105/PLANTS1040.json','results/grow_prior_1040_20261105/RESERVATIONS1040.json','scripts/cl1035_stage0.py']
 for rel in rels:files.append(pin(locate(rel)))
 for rel in ['results/hybrid_naming_1019_20261104/generated/batch_engine','results/language_naming_1013_20261104/generated/A27_N83.actions','results/language_naming_1013_20261104/generated/models/A27_order5.bin','results/root_prior_1048_20261105/generated/tables/A4_A27.logs','results/root_prior_1048_20261105/generated/tables/A4_A27.dest']:
  files.append(pin(locate(rel)))
 menu=locate('results/language_naming_1013_20261104/generated/EYE_MENU_A27.json');files.append(pin(menu));x=read(menu)
 entries=[row for v in x.values()if isinstance(v,list)for row in v if isinstance(row,dict)and list(map(len,row.get('prefixes',[])))==SHAPE]
 assert len(entries)==512,len(entries);ep=G/'EXCLUDED512_A27.json';write(ep,entries)
 write(R/'PINS1051.json',dict(start_utc=START.isoformat(),files=files,excluded_512=pin(ep),excluded_shape=SHAPE,eye_packet_read_or_hashed=False,eye_packet_sha256_from_historical_metadata='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',ownership=['scripts/as1051_*',str(R),'notes/A4_SHORT_NAMING_20261105.md','notes/IDEAS.md','README.md','notes/pending/*_IDEAS_ROWS.md','research map generated files'],seeds='1051xxxxxx'))
 ids=set();hashes=set();seen={};inventory=[];coverage=set();heads={};allowlist=[]
 def scan(x,key='',trail=''):
  if isinstance(x,dict):
   for k,v in x.items():scan(v,k.lower(),trail+'/'+key)
  elif isinstance(x,list):
   if any(z in trail+'/'+key for z in ['book','reserv','used_ids','source_ids']):ids.update(v for v in x if type(v)is int and 10<v<100000)
   for v in x:scan(v,key,trail)
  elif type(x)is int and key in ['id','book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']and 10<x<100000:
   if key!='id'or'book'in trail:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
   hashes.update(re.findall(r'(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])',x))
 steps=[1004,*range(1006,1051)]
 for b in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  if not(b/'.git').exists():continue
  heads[str(b)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=b,text=True).strip()
  paths=subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','--','results'],cwd=b,text=True).splitlines()
  safe=[]
  for rel in paths:
   low=rel.lower()
   if any(z in low for z in ['joint_long_964','jl964','longjob','long_job','/generated/','/raw/','/truth/','/answers/']):continue
   if not rel.endswith('.json')or len(Path(rel).parts)!=3:continue
   if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel)for n in steps):continue
   if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',Path(rel).name,re.I):continue
   safe.append(rel)
  allowed={rel for rel in safe if re.search('RESERV|PINS|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION',Path(rel).name,re.I)}
  for k in range(0,len(safe),300):
   rr=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"books"','HEAD','--',*safe[k:k+300]],cwd=b,text=True,capture_output=True);assert rr.returncode in[0,1];allowed.update(s.removeprefix('HEAD:')for s in rr.stdout.splitlines())
  allowlist.append(dict(clone=str(b),paths=sorted(allowed)))
 write(G/'freshness_allowlist.json',allowlist)
 for row in allowlist:
  b=Path(row['clone'])
  for rel in row['paths']:
   content=subprocess.check_output(['git','show','HEAD:'+rel],cwd=b);h=hashlib.sha256(content).hexdigest()
   inventory.append(dict(clone=str(b),path=rel,sha256=h,bytes=len(content)))
   if h not in seen:
    x=json.loads(content);scan(x);seen[h]=True
   coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel))
 write(G/'freshness_inventory.json',dict(files=inventory,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
 # Candidate reservations only. They are not planted or fetched before admission.
 candidates=[b for b in range(58500,59000)if b not in ids][:12]
 write(R/'RESERVATIONS1051.json',dict(status='FROZEN_ACCESSIBLE_METADATA_AUDIT',heads=heads,manifests=len(inventory),unique_manifests=len(seen),coverage=sorted(coverage),missing_steps=sorted(set(steps)-coverage),used_or_reserved_book_ids=sorted(ids),reserved_gate_candidates=candidates,selected_gate_books=[],gate_plants=0,pilot_books=[56602,56603],pilot_status='already_exposed1040development',inventory=pin(G/'freshness_inventory.json'),allowlist=pin(G/'freshness_allowlist.json'),protected_filter='1035 positive metadata filter; exclude protected longjob aliases before any content read. 1045/1050 protected namespaces supply no new source claim.',seeds='1051xxxxxx',final_refresh_required_before_gate=True))
 clock('stage0_complete',manifests=len(inventory),coverage=len(coverage))
if __name__=='__main__':main()
