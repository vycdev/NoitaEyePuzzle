import sys;sys.dont_write_bytecode=True
from cl1035_common import *
clock('stage0_start')
old=read(ROOT/'results/cl_ladder_1031_20261104/PINS1031.json')
files=[]
for x in old['files']:
 assert sha(x['path'])==x['sha256'],('PRESERVED_PIN_CHANGED',x['path'])
 files.append(pin(x['path']))
extra=['scripts/cl1031_portfolio.cpp','results/cl_ladder_1031_20261104/generated/portfolio','results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json','results/cl_ladder_1031_20261104/CENSUS_PROTOCOL1031.json','results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json','results/cl_ladder_1031_20261104/LADDER_16_OUTPUT_SEAL1031.json','results/cl_ladder_1031_20261104/LADDER_151_OUTPUT_SEAL1031.json','results/cl_ladder_1031_20261104/generated/root_engine','results/cl_ladder_1031_20261104/OWNER_GATE_OUTPUT_SEAL1031.json']
for rel in extra:files.append(pin(ROOT/rel))
ladder=read(ROOT/'results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json')
for c in ladder['calls']:
 if c['rung']=='16':
  for p in [c['packet']['path'],c['answer']]: files.append(pin(p))
for rel in ['LADDER_16_OUTPUT_SEAL1031.json','LADDER_151_OUTPUT_SEAL1031.json']:
 for x in read(ROOT/'results/cl_ladder_1031_20261104'/rel)['outputs']:
  assert sha(x['path'])==x['sha256'];files.append(pin(x['path']))
f=read(ROOT/'results/cl_ladder_1031_20261104/PINS1031.json')
write(R/'PINS1035.json',dict(start_utc=START.isoformat(),files=files,eye_packet_sha256_from_committed_metadata=f['eye_packet_sha256_from_committed_metadata'],framing_metadata=f['framing_metadata'],eye_packet_read=False,menu_read=False,score_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',model='unchanged CL A27 full keyword domain and free common naming',owned_paths=['scripts/cl1035_*','results/cl_short_1035_20261104/','notes/CL_SHORT_CRIBS_20261104.md','notes/pending/step1035_IDEAS_ROWS.md']))
# Locate only finite committed metadata; never traverse scientific input containers.
ids=set();hashes=set();files=[];heads={};coverage=set();book_mentions=[];fields=[]
def scan(x,p):
 if isinstance(x,dict):
  for k,v in x.items():
   low=k.lower()
   if low in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id'] and str(v).isdigit():
    ids.add(int(v))
    if 56400<=int(v)<=56408:book_mentions.append(dict(path=str(p),book=int(v),role=x.get('role'),seed=x.get('seed')))
   if low.endswith('ids') and any(z in low for z in ['used','reserved','book','source','gutenberg']):
    vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];ids.update(int(z)for z in vs if str(z).isdigit());fields.append(dict(path=str(p),field=k))
   scan(v,p)
 elif isinstance(x,list):
  for v in x:scan(v,p)
 elif isinstance(x,str):
  if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
  for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:ids.update(map(int,re.findall(pat,x)))
for c in [L1]+[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]:
 if not(c/'.git').exists():continue
 heads[str(c)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip()
 tracked=subprocess.check_output(['git','ls-files','-z','results'],cwd=c,text=True).split('\0')
 candidates=[p for p in tracked if p.endswith('.json') and '/generated/'not in p and not any(z in p.lower()for z in ['joint_long_964','jl964','longjob','long_job','/raw/','/truth/','/answers/']) and not p.startswith('results/cl_census_anneal_1035_')]
 allow={p for p in candidates if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL',Path(p).name,re.I)}
 safe=[p for p in candidates if not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
 for k in range(0,len(safe),300):
  if not safe[k:k+300]:continue
  found=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"','--',*safe[k:k+300]],cwd=c,text=True,capture_output=True);assert found.returncode in [0,1];allow.update(found.stdout.splitlines())
 for rel in sorted(allow):
  p=c/rel
  if not p.exists():continue
  try:scan(read(p),p)
  except(ValueError,UnicodeError):continue
  files.append(pin(p))
  for n in [1004,*range(1006,1035)]:
   if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel):coverage.add(n)
write(G/'reservation_inventory.json',dict(files=files,ids=sorted(ids),hashes=sorted(hashes),fields=fields,book_mentions=book_mentions))

ids.update(range(56400,56409));ids.update([56602,56603,56605,56608])
chosen=[x for x in range(56900,57000)if x not in ids][:12]
write(R/'RESERVATIONS1035.json',dict(status='AUDITED_CANDIDATES_RESERVED',heads=heads,manifests=len(files),explicit_fields=len(fields),coverage=sorted(coverage),missing_step_metadata=sorted({1004,*range(1006,1035)}-coverage),inventory=pin(G/'reservation_inventory.json'),reserved_ids=chosen,reserved_gate_books=chosen[:4],excluded_owner_ids=list(range(56400,56409))+[56602,56603,56605,56608],seeds='1035xxxxxx',eye_null_seeds='1035900000+4j+i',gate_plants_generated=0,final_delta_required=True))
import shutil
shutil.copyfile(ROOT/'results/cl_census_anneal_1030_20261104/generated/root_engine',G/'root_engine');(G/'root_engine').chmod(0o755)
shutil.copyfile(ROOT/'results/cl_ladder_1031_20261104/generated/independent992',G/'independent992');(G/'independent992').chmod(0o755)
write(R/'BUILD1035.json',dict(root_binary=pin(G/'root_engine'),independent_binary=pin(G/'independent992'),workers_max=2,threads=1,unchanged_binaries=True))
clock('stage0_complete',manifests=len(files),coverage=sorted(coverage),reserved_ids=chosen)
