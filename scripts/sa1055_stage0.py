from sa1055_common import *
DENY=['joint_long','jl964','longjob','long_job','cl_census_anneal_1035','m81_1054','marathon81','lj1050','1053','/generated/','/raw/','/truth/','/answers/']
STEPS={1004,*range(1006,1055)}
def audit(tag):
 clock('audit_'+tag);subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 rows=[];cache=set();ids=set();hashes=set();heads=[];coverage=set()
 def walk(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():walk(v,kk.lower())
  elif isinstance(x,list):
   if any(s in k for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used']):ids.update(int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit())
   for v in x:walk(v,k)
  elif isinstance(x,int)and k in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not(root/'.git').exists():continue
  for ref in ['HEAD','origin/main']if root==ROOT else ['HEAD']:
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=head))
   paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'--','results'],cwd=root,text=True).splitlines();safe=[]
   for p in paths:
    if any(s in p.lower()for s in DENY)or not p.endswith('.json')or len(Path(p).parts)!=3:continue
    if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS):continue
    if re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):continue
    if not re.search(r'RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION|PINS|REPAIR',Path(p).name,re.I):continue
    safe.append(p)
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in safe).encode());pos=0
   for p in safe:
    end=raw.index(b'\n',pos);size=int(raw[pos:end].split()[-1]);pos=end+1;data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest();rows.append(dict(root=str(root),head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in cache:cache.add(h);walk(json.loads(data))
 inv=dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),heads=heads,coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),filter=DENY)
 write(G/f'freshness_{tag}.json',inv);write(R/f'FRESHNESS_{tag}1055.json',dict(inventory=pin(G/f'freshness_{tag}.json'),metadata=len(rows),unique_blobs=len(cache),coverage=inv['coverage'],missing_steps=inv['missing_steps'],protected_names_excluded_before_reads=True));return inv

def main():
 t=time.monotonic();clock('stage0_start')
 files=['scripts/fnc972_reference.py','scripts/fnc972_rules.cpp','scripts/fnc972_engine.cpp','scripts/fnrt976_engine.cpp','scripts/fnb977_engine.cpp','scripts/rt1052_anneal.cpp','scripts/rt1052_nulls.py','scripts/gp1040_plants.py','scripts/gp1040_sources.py','scripts/gr1029_helpers.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/efrt959_port_frame.py','results/free_naming_crib_972_20261103/ENGINE_SPEC.md','results/fn_beam_977_20261103/MODELS.json','results/grow_prior_1040_20261105/PRIORS1040.json','results/redteam_p1_anneal_1052_20261105/CONSTRUCTION_REPAIR1052.json','results/redteam_p1_anneal_1052_20261105/RESERVATIONS1052.json','results/eye_framing_redteam_959_20261103/FRAMING_SPEC959.md','results/eye_framing_redteam_959_20261103/PINS.json']
 paths=[ROOT/p for p in files];models=[L3/'results/fn_beam_977_20261103/generated/models/A27.bin',L3/'results/language_naming_1013_20261104/generated/models/A27_order5.bin']
 # Discover only these exact permitted model locations, with repository fallback.
 resolved=[]
 for p in models:
  q=p if p.exists()else ROOT/p.relative_to(L3)
  if q.exists():resolved.append(q)
 eye=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 eye_pin=pin(eye)if eye.exists()else dict(path=str(eye),sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',missing=True)
 assert eye_pin['sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 write(R/'PINS1055.json',dict(start_utc=START.isoformat(),files=[pin(p)for p in paths],models=[pin(p)for p in resolved],eye=eye_pin,eye_hash_only=True,workers=2,library_threads=1,budget_machine_minutes=200,closeout_reserved_minutes=20,owned=['scripts/sa1055_*','results/short_anneal_1055_20261105/','notes/SHORT_ANNEAL_20261105.md','notes/pending/step1055_IDEAS_ROWS.md']))
 inv=audit('INITIAL');used=set(inv['ids']);cat=read(L3/'results/skeleton_fields_1026_20261104/generated/CATALOG_A27.json')['ids'];random.Random(1055000000).shuffle(cat);chosen=[i for i in cat if i not in used][:24];assert len(chosen)==24
 write(R/'RESERVATIONS1055.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=i,A=27,role='reserved_candidate')for i in chosen],plant_count=0,seeds='1055xxxxxx',audit=pin(R/'FRESHNESS_INITIAL1055.json'),retired1052_included=True,refresh_before_plant=True))
 charge('stage0',time.monotonic()-t);clock('stage0_complete',reserved=len(chosen))
if __name__=='__main__':main()
