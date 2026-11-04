from rsync997_common import *
def main():
 paths=['scripts/m71_996_common.py','scripts/m71_996_source.py','scripts/m71_996_models.py','scripts/m71_996_native.py','scripts/m71_996_sweep.cpp','scripts/m71_996_nulls.py','scripts/m71_996_nullcert.py','scripts/m71_996_null_kernel.cpp','scripts/m71_996_null_detect.cpp','scripts/efrt959_nulls.py','scripts/c1k1_eye_frame933.py','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','results/marathon71_996_20261104/COMMITTED_BOOKS996.json','results/marathon71_996_20261104/SOURCE_SUPPLEMENT996.json','results/marathon71_996_20261104/SCREEN_SOURCES996.json','results/numeric_free_naming_994_20261104/SOURCES994.json','notes/IDEAS.md','data/research-map.json']
 pins=[]
 for p in paths:
  h=sha(ROOT/p);assert h==hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p])).hexdigest();pins.append(dict(path=p,sha256=h))
 old=read(ROOT/'results/marathon71_996_20261104/COMMITTED_BOOKS996.json');ids=set(old['excluded_ids']);hs=set(old['excluded_hashes']);urls=set();audit=[]
 # Complete committed metadata filename inventory; no generated/answers/job copy access.
 files=subprocess.check_output(['git','ls-files','results/*/SOURCE*.json','results/*/BOOKS*.json','results/*/FRESHNESS*.json','results/*/GATE*FREEZE*.json'],text=True).splitlines()
 files=sorted(p for p in files if '/generated/'not in p and not any(s in p for s in ['joint_long_964','jl964','resync_mask_997']))
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in ['book','book_id','bid']and isinstance(v,int):ids.add(v)
    if k in ['excluded_ids','excluded_book_ids','gate_books','pilot_books','explicit_books']and isinstance(v,list):ids.update(a for a in v if isinstance(a,int))
    walk(v,k)
  elif isinstance(x,list):
   for v in x:walk(v,key)
  elif isinstance(x,str):
   if re.fullmatch('[a-f0-9]{64}',x):hs.add(x)
   for a in re.findall(r'(?:pg|epub/)(\d+)',x):ids.add(int(a))
   if x.startswith('http'):urls.add(x)
 for p in files:walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
 write(R/'SOURCE_INVENTORY997.json',dict(manifests=audit,manifest_count=len(audit),excluded_ids=sorted(ids),excluded_hashes=sorted(hs),excluded_urls=sorted(urls),includes_994_manifest=True,scope='Committed public source metadata only. Long-job and generated answer namespaces excluded. Numeric994 NOAA source URLs retained too.'))
 write(R/'PINS997.json',dict(head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rows=pins,packet_sha256_from_metadata=PACKET_SHA,packet_read_or_hashed=False,owned=['scripts/rsync997_*','results/resync_mask_997_20261104/','notes/RESYNC_MASK_20261104.md','notes/pending/step997_IDEAS_ROWS.md'],workers_max=2,start_utc=START.isoformat(),hard_awake_seconds=14400,machine_seconds=18000))
 # Copy dependencies rather than import their mkdir/clock side effects.
 for suffix in ['nulls.py','nullcert.py','null_kernel.cpp','null_detect.cpp']:
  s=(ROOT/('scripts/m71_996_'+suffix)).read_text().replace('from m71_996_common import *','from rsync997_common import *')
  (ROOT/('scripts/rsync997_'+suffix)).write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rsync997_null_kernel.cpp'),str(ROOT/'scripts/rsync997_null_detect.cpp'),'-o',str(G/'null.dylib')],check=True)
 write(R/'DEPENDENCIES997.json',dict(null_builder='996 production904/759 and independent959 certificate; owned imports only',binary_sha256=sha(G/'null.dylib'),sweep_framework='996 exact whole-key loop copied when member codecs are implemented'))
if __name__=='__main__':stage('stage0_pins',main)
