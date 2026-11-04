from osf999_common import *
import shutil
def locate(rel):
 for base in [ROOT,*[Path.home()/('code/NoitaEyePuzzle'+(''if k==1 else'-lane'+str(k)))for k in range(1,16)]]:
  p=base/rel
  if p.is_file():return p
 raise FileNotFoundError(rel)
def main():
 paths=['scripts/rsync997_common.py','scripts/rsync997_source.py','scripts/rsync997_sources.py','scripts/rsync997_nulls.py','scripts/rsync997_nullcert.py','scripts/rsync997_null_kernel.cpp','scripts/rsync997_null_detect.cpp','scripts/rsync997_leading944.py','scripts/rsync997_legacy_models.py','scripts/c1k1_eye_frame933.py','scripts/fnb977_setup.py','results/fn_beam_977_20261103/MODELS.json','results/resync_mask_997_20261104/PINS997.json','notes/IDEAS.md','data/research-map.json']
 pins=[dict(path=p,sha256=sha(ROOT/p))for p in paths]
 modelmeta=read(ROOT/'results/fn_beam_977_20261103/MODELS.json');models=[]
 for m in modelmeta['models']:
  try:
   p=locate(m['path']);assert sha(p)==m['sha256'];shutil.copyfile(p,G/f'models/A{m["A"]}.bin');models.append(dict(**m,located=str(p)))
  except FileNotFoundError:models.append(dict(**m,missing=True))
 for suffix in ['source.py','sources.py','nulls.py','nullcert.py','null_kernel.cpp','null_detect.cpp','leading944.py','legacy_models.py']:
  src=ROOT/('scripts/rsync997_'+suffix)
  s=src.read_text().replace('rsync997_common','osf999_common').replace('rsync997_sources','osf999_sources')
  (ROOT/('scripts/osf999_'+suffix)).write_text(s)
 for alpha,bid in [('A27',4980),('A27',2917),('A30',11940),('A30',13593)]:
  rel=f'results/marathon71_996_20261104/generated/books/{alpha}_{bid}.txt'
  try:p=locate(rel);shutil.copyfile(p,G/'books'/p.name)
  except FileNotFoundError:pass
 write(R/'PINS999.json',dict(head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rows=pins,models=models,model_order_note='977 supplies frozen order4 only; no order5 model exists in its committed metadata.',packet_sha256_from_metadata=PACKET_SHA,packet_read_or_hashed=False,owned=['scripts/osf999_*','results/obs_state_999_20261104/','notes/OBSERVABLE_STATE_20261104.md','notes/pending/step999_IDEAS_ROWS.md'],workers_max=2,start_utc=START.isoformat(),hard_awake_seconds=14400,machine_seconds=18000))
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/osf999_null_kernel.cpp'),str(ROOT/'scripts/osf999_null_detect.cpp'),'-o',str(G/'null.dylib')],check=True)
 # Public committed metadata inventory, never generated answers or long-job paths.
 files=subprocess.check_output(['git','ls-files','results/*/SOURCE*.json','results/*/BOOKS*.json','results/*/FRESHNESS*.json','results/*/GATE*FREEZE*.json','results/*/COMMITTED_BOOKS*.json'],text=True).splitlines()
 files=sorted(p for p in files if '/generated/'not in p and not any(s in p for s in ['joint_long_964','jl964','obs_state_999']))
 ids=set();hs=set();audit=[]
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():
    if a.isdigit()and 10<int(a)<100000:ids.add(int(a))
    walk(b,a)
  elif isinstance(x,list):
   for v in x:walk(v,k)
  elif isinstance(x,int):
   if ('book'in k or k in ['bid','excluded_ids','candidate_order','candidates','explicit_books','chosen','A27','A30'])and 10<x<100000:ids.add(x)
  elif isinstance(x,str):
   if re.fullmatch('[a-f0-9]{64}',x):hs.add(x)
   for a in re.findall(r'(?:pg|epub/)(\d+)',x):ids.add(int(a))
 for p in files:
  try:walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
  except json.JSONDecodeError:raise
 write(R/'SOURCE_INVENTORY999.json',dict(manifests=audit,manifest_count=len(audit),excluded_ids=sorted(ids),excluded_hashes=sorted(hs),numeric_dictionary_keys_included=True))
 print(canon(dict(pins=len(pins),models=models,source_manifests=len(audit),excluded_ids=len(ids))))
if __name__=='__main__':stage('stage0_pins',main)
