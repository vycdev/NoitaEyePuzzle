from ac1066_common import *
STEPS={1004,*range(1006,1067)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
# Reuse the corrected 1063 audit with our stricter pre-listing exclusions,
# wider step coverage, and explicit books-field discovery.
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1035_plus1063_exclusions1066','exec'),globals())
def main():
 clock('stage0_before')
 if (G/'freshness_1066_inventory.json').exists():
  x=read(G/'freshness_1066_inventory.json');coverage=sorted({n for r in x['files'] for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',r['path'])})
  inv=dict(ids=x['ids'],hashes=x['hashes'],observations=len(x['files']),unique_blobs=len({r['sha256']for r in x['files']}),coverage=coverage,missing_steps=sorted(STEPS-set(coverage)),inventory=pin(G/'freshness_1066_inventory.json'),filter=DENY,heads=[dict(lane=l,head=h)for l,h in sorted({(r['lane'],r['head'])for r in x['files']})],administrative_resume='Completed audit retained after emptyEnglish browse catalogue; no plants generated.')
 else:inv=audit('1066')
 used=set(inv['ids']);catalogues={};chosen={} 
 for a,lang,n in [(27,'en',40),(30,'fi',6)]:
  if a==27:
   ids=[];sources=[]
   for offset in [1001,1026,1051]:
    dest=G/f'catalogue_en_{offset}.html';url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
    if not dest.exists():dest.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    ids+=list(map(int,re.findall(r'/ebooks/(\d+)',dest.read_text())));sources.append(dict(url=url,pin=pin(dest)))
   ids=sorted(set(ids))
  else:
   dest=locate('results/skeleton_fields_1026_20261104/generated/CATALOG_A30.json');ids=read(dest)['ids'];sources=[dict(source=pin(dest))]
  random.Random(1066000000+a).shuffle(ids)
  chosen[a]=[v for v in ids if v not in used][:n];assert len(chosen[a])==n,(lang,len(ids))
  catalogues[a]=dict(sources=sources,ids=len(ids))
 books=[dict(book=v,A=27,role='plant_candidate'if i<8 else'decoy_candidate')for i,v in enumerate(chosen[27])]+[dict(book=v,A=30,role='conditional_finnish')for v in chosen[30]]
 write(R/'RESERVATIONS1066.json',dict(status='RESERVED_BEFORE_ANY_NEW_PLANT',audit={k:v for k,v in inv.items()if k not in['ids','hashes']},reserved_ids=[b['book']for b in books],used_ids=[],books=books,catalogues=catalogues,seeds='1066xxxxxx',plant_count=0,scope='Committed top-level source metadata only. Numeric1045/1050 and everytt1015/tolerant alias excluded in Git pathspecs before listing; protected contents never parsed.',required_coverage=sorted(STEPS),own1066_reservation_written_after_audit=True))
 metadata=read(ROOT/'results/a4_short_naming_1051_20261105/PINS1051.json');subset=metadata['excluded_512'];assert sha(subset['path'])==subset['sha256']
 eye=locate('results/finnish_natural_1004_20261104/generated/EYE_INPUT.json')
 files=[pin(ROOT/'scripts'/v)for v in ['hy1019_engine.cpp','cr1033_roots.cpp','hy1019_eye_nulls.py','a27_eye947_null759.cpp','a27_eye947_detect759.cpp','an1063_plants.py','tp1057_plants.py','mt1053_plants.py','rt1052_sources.py','cl1035_stage0.py','an1063_stage0.py']]
 oldbinary=locate('results/hybrid_naming_1019_20261104/generated/batch_engine');files.append(pin(oldbinary))
 for folder,seal in [('tied_faithful_1057_20261105','PILOT_INPUT_SEAL1057.json'),('anneal48_1063_20261105','DEVELOPMENT_INPUT_SEAL1063.json')]:
  s=ROOT/'results'/folder/seal;files.append(pin(s))
  for c in read(s)['cases']:
   if c['kind']!='plant':continue
   for k in ['packet','answer']:
    p=c[k];assert sha(p['path'])==p['sha256'];files.append(pin(p['path']))
 for f in ['LADDER1063.json','DEVELOPMENT_OUTPUT_SEAL1063.json','NEW_ANATOMY1063.json','LADDER_FREEZE1063.json','GENERATED_MANIFEST1063.json']:
  files.append(pin(ROOT/'results/anneal48_1063_20261105'/f))
 # Hash exposed ladder streams named by the sealed output inventory, no directory scan.
 seal=read(ROOT/'results/anneal48_1063_20261105/DEVELOPMENT_OUTPUT_SEAL1063.json')
 def output_pins(x):
  if isinstance(x,dict):
   if 'path'in x and 'sha256'in x and '/outputs/'in x['path']:
    assert sha(x['path'])==x['sha256'];files.append(pin(x['path']))
   else:
    for v in x.values():output_pins(v)
  elif isinstance(x,list):
   for v in x:output_pins(v)
 output_pins(seal)
 for a in [27,30]:
  p=locate(f'results/language_naming_1013_20261104/generated/A{a}_N83.actions');files.append(pin(p));shutil.copyfile(p,G/f'tables/A{a}.actions')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cr1033_roots.cpp'),'-o',str(G/'ac1066_census')],check=True)
 files.append(pin(G/'ac1066_census'))
 write(R/'PINS1066.json',dict(start_utc=START.isoformat(),files=files,subset_hash_only=subset,eye_packet_hash_only=pin(eye),engine='Unchanged1019propagate included by unchangedcr1033_roots.cpp; no language table, no naming branch.',workers=1,library_threads=1,oldbinary=pin(oldbinary),eye_content_opened=False,stage2_cutoff_utc=(START+dt.timedelta(minutes=150)).isoformat(),numerical_cutoff_utc=(START+dt.timedelta(minutes=175)).isoformat(),overall_cutoff_utc=(START+dt.timedelta(minutes=190)).isoformat()))
 clock('stage0_complete',reserved=len(books),observations=inv['observations'])
if __name__=='__main__':main()
