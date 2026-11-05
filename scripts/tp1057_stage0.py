"""Committed metadata freshness audit, protected paths filtered before reads."""
from tp1057_common import *
STEPS={1004,*range(1006,1057)}
DENY=['joint_long','jl964','longjob','long_job','lj1050','tt1015_remainder_1050','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def audit():
 clock('stage0_freshness_before');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 rows=[];seen=set();ids=set();hashes=set();coverage=set();heads=[];allowlist=[]
 def walk(x,key='',trail=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower(),trail+'/'+key)
  elif isinstance(x,list):
   if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):ids.update(int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit())
   for v in x:walk(v,key,trail)
  elif isinstance(x,int)and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
   hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not(root/'.git').exists():continue
  for ref in (['HEAD','origin/main']if root==ROOT else ['HEAD']):
   print('audit_lane',lane,ref,flush=True)
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=head))
   specs=[f':(glob)results/*/*{tag}*.json' for tag in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION']]
   excludes=[':(exclude)results/'+v+'*' for v in ['joint_long','jl964','longjob','long_job','lj1050','tt1015_remainder_1050','cl_census_anneal_1035']]
   paths=subprocess.check_output(['git','ls-files','--',*specs,*excludes],cwd=root,text=True).splitlines()
   if ref=='origin/main':
    paths+=subprocess.check_output(['git','diff','--name-only','HEAD',ref,'--',*specs,*excludes],cwd=root,text=True).splitlines()
   paths=sorted(set(paths));safe=[]
   for p in paths:
    if any(v in p.lower()for v in DENY):continue
    if not p.endswith('.json')or len(Path(p).parts)!=3:continue
    if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS):continue
    if re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):continue
    safe.append(p)
   allowed={p for p in safe if re.search(r'RESERV|SOURCE|BOOK|CORPUS|USAGE|SELECTION',Path(p).name,re.I)}
   allowed=sorted(allowed);allowlist.append(dict(root=str(root),head=head,paths=allowed))
   check=subprocess.check_output(['git','cat-file','--batch-check'],cwd=root,input=''.join(head+':'+p+'\n' for p in allowed).encode()).decode().splitlines()
   allowed=[p for p,line in zip(allowed,check) if not line.endswith(' missing')]
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in allowed).encode());pos=0
   for p in allowed:
    end=raw.index(b'\n',pos);size=int(raw[pos:end].split()[-1]);pos=end+1;data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
    rows.append(dict(root=str(root),head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in seen:
     seen.add(h)
     try:walk(json.loads(data))
     except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),allowlist=allowlist))
 return dict(ids=sorted(ids),hashes=sorted(hashes),heads=heads,manifests=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),filter=DENY)
def main():
 clock('stage0_before');files=[]
 for rel in ['scripts/hy1019_engine.cpp','scripts/mt1053_plants.py','scripts/mt1053_ties.py','scripts/mtn973_engine.cpp','scripts/mtn973_rules.cpp','scripts/rt1052_anneal.cpp','scripts/rt1052_nulls.py','scripts/gr1029_helpers.py','scripts/rt1052_physical.py','scripts/gp1040_plants.py','scripts/gp1040_sources.py','scripts/rp1048_predict.cpp','scripts/rp1048_common.py','scripts/mtn973_detect.cpp','scripts/mtn973_ties.py','scripts/mtn973_independent.py','scripts/cl1035_stage0.py','results/map_tied_naming_973_20261103/TIE_FREEZE.json','results/hybrid_naming_1019_20261104/BUILD1019.json','results/a4_short_naming_1051_20261105/ANATOMY1051.json','results/a4_short_naming_1051_20261105/PILOT1051.json','results/redteam_p1_anneal_1052_20261105/FRESH1052.json','results/redteam_p1_anneal_1052_20261105/RESERVATIONS1052.json']:
  files.append(pin(ROOT/rel))
 for rel in ['results/hybrid_naming_1019_20261104/generated/batch_engine','results/redteam_p1_anneal_1052_20261105/generated/anneal','results/language_naming_1013_20261104/generated/A27_N83.actions','results/language_naming_1013_20261104/generated/models/A27_order5.bin','results/root_prior_1048_20261105/generated/tables/A4_A27.logs']:
  files.append(pin(locate(rel)))
 assert files[-5]['sha256']==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
 # Only positions, lengths, offsets. No arrow maps, Eye characters or tie classes.
 path=ROOT/'results/map_tied_p1_1053_20261105/GEOMETRY1053.json'
 raw=subprocess.check_output(['git','show','HEAD:'+str(path.relative_to(ROOT))]);maps=json.loads(raw)['passages']
 keep=['i','j','start','end','other_start','other_end','length','offset']
 geometry=[{k:h[k]for k in keep if k in h}for h in maps];assert len(geometry)==18
 assert all(h['length']==h['end']-h['start']==h['other_end']-h['other_start']for h in geometry)
 write(R/'GEOMETRY1057.json',dict(indexing='zero-based c1; exclusive ends',passages=geometry,source_path=str(path.relative_to(ROOT)),source_sha256=hashlib.sha256(raw).hexdigest(),read_projection=keep,only_geometry_used=True))
 write(R/'PINS1057.json',dict(start_utc=START.isoformat(),files=files,geometry=pin(R/'GEOMETRY1057.json'),workers=1,library_threads=1,machine_budget_minutes=190,closeout_reserved_minutes=20,eye_search=False,menu_content_read=False,eye_tie_clauses_read=False))
 inv=audit();used=set(inv['ids']);catalog=read(locate('results/skeleton_fields_1026_20261104/generated/CATALOG_A27.json'))['ids'];random.Random(1057000000).shuffle(catalog)
 chosen=[int(v)for v in catalog if int(v)not in used][:36];assert len(chosen)==36
 compact={k:v for k,v in inv.items()if k not in ['ids','hashes']};compact.update(used_or_reserved_id_count=len(inv['ids']),source_hash_count=len(inv['hashes']))
 write(R/'RESERVATIONS1057.json',dict(status='RESERVED_BEFORE_ANY_PLANT',audit=compact,books=[dict(book=v,A=27,role='development'if i<12 else'pilot'if i<20 else'owner_gate'if i<28 else'reserve')for i,v in enumerate(chosen)],reserved_ids=chosen,used_ids=[],plant_count=0,seeds='1057xxxxxx',retired1052_included=True,missing_metadata_scope='Protected1050/longjob namespaces excluded before reads; no freshness assertion for their private contents.'))
 clock('stage0_checkpoint',manifests=inv['manifests'],reserved_ids=chosen)
if __name__=='__main__':main()
