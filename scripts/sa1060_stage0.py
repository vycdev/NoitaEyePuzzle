from sa1060_common import *
DENY=['joint_long','jl964','longjob','long_job','cl_census_anneal_1035','m81_1054','marathon81','lj1050','1009','/generated/','/raw/','/truth/','/answers/']
STEPS={1004,*range(1006,1060)}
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
    if ('1057' in p or '1059' in p) and not re.search(r'RESERV',Path(p).name,re.I):continue
    if re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):continue
    if not re.search(r'RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION|PINS|REPAIR',Path(p).name,re.I):continue
    safe.append(p)
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in safe).encode());pos=0
   for p in safe:
    end=raw.index(b'\n',pos);size=int(raw[pos:end].split()[-1]);pos=end+1;data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest();rows.append(dict(root=str(root),head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in cache:cache.add(h);walk(json.loads(data))
 inv=dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),heads=heads,coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),filter=DENY)
 write(G/f'freshness_{tag}.json',inv);write(R/f'FRESHNESS_{tag}1060.json',dict(inventory=pin(G/f'freshness_{tag}.json'),metadata=len(rows),unique_blobs=len(cache),coverage=inv['coverage'],missing_steps=inv['missing_steps'],protected_names_excluded_before_reads=True));return inv

def main():
 import shutil
 clock('stage0_start');inv=audit('INITIAL')
 old=read(ROOT/'results/short_anneal_1055_20261105/RESERVATIONS1055.json');gate=[35414,49621,47634,75017];assert not set(gate)&set(old['used_ids'])
 # An unplanted 1055 reservation may be carried forward; any other reservation collision retires it.
 collisions=[]
 for row in inv['files']:
  if 'short_anneal_1055_'in row['path']:continue
  raw=subprocess.check_output(['git','show',row['head']+':'+row['path']],cwd=row['root'],text=True)
  doc=json.loads(raw)
  # Inherited forbidden unions are exposure inventories, not another task's reservation.
  actual={k:doc[k]for k in ['reserved_ids','used_ids','gate_books','pilot_books','spare_books','books']if k in doc}
  if any(re.search(r'(?<!\d)'+str(b)+r'(?!\d)',json.dumps(actual))for b in gate):collisions.append(row)
 prior=read(ROOT/'results/short_anneal_1055_20261105/CLOSE1055.json')
 catp=L3/'results/skeleton_fields_1026_20261104/generated/CATALOG_A27.json'
 cat=read(catp)['ids'];random.Random(1060000000).shuffle(cat);fresh=[b for b in cat if b not in inv['ids']and b not in [75411,74886,37908,72157]][:24]
 assert len(fresh)==24
 books=[];reject=[]
 from sa1060_sources import fetch
 for bid in fresh:
  try:
   b=fetch(bid);assert not({b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}&set(inv['hashes']))
  except (OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=bid,reason=str(e)));continue
  books.append(b)
  if len(books)==(8 if collisions else 4):break
 assert len(books)==(8 if collisions else 4)
 if not collisions:
  for bid in gate:
   b=fetch(bid);previous=next(x for x in old['books']if x['book']==bid)
   assert b['raw_sha256']==previous['raw_sha256']and b['normalized_sha256']==previous['normalized_sha256']
   books.append(b)
 else:gate=[b['book']for b in books[4:]]
 pools=dict(development=[b['book']for b in books[:4]],sanity_and_shorter=[b['book']for b in books[:4]],gate=gate)
 write(R/'RESERVATIONS1060.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=[b['book']for b in books],used_ids=[],books=books,pool_roles=pools,plant_count=0,seeds='1060xxxxxx',gate_carry_forward=not bool(collisions),gate_collision_metadata=collisions,rejected=reject,prior1055_gate_unplanted=True,audit=pin(R/'FRESHNESS_INITIAL1060.json'),exposed1055_excluded=[75411,74886,37908,72157]))
 paths=[ROOT/f'scripts/sa1055_{x}'for x in ['common.py','engine.cpp','rules.cpp','physical.py','controls.py','run.py','sources.py','campaign.py','nulls.py','models.py']]
 paths += [ROOT/'scripts'/x for x in ['rt1052_anneal.cpp','rt1052_nulls.py','gp1040_plants.py','gp1040_sources.py','gr1029_helpers.py','efrt959_frame.py','efrt959_nulls.py','efrt959_port_frame.py']]
 paths += [ROOT/'results'/x for x in ['short_anneal_1055_20261105/generated/anneal','short_anneal_1055_20261105/generated/models/A27_order4.bin','short_anneal_1055_20261105/MODELS1055.json','short_anneal_1055_20261105/FREEZE1055.json','grow_prior_1040_20261105/PRIORS1040.json','eye_framing_redteam_959_20261103/FRAMING_SPEC959.md','eye_framing_redteam_959_20261103/PINS.json']]
 model=ROOT/'results/short_anneal_1055_20261105/generated/models/A27_order4.bin';assert sha(model)=='999d55fe34a6b5654b8c736fcaa972defef46aa8fcd7f44ee0c8ff0d60c2ff9a';shutil.copyfile(model,G/'models/A27_order4.bin')
 mp=read(ROOT/'results/short_anneal_1055_20261105/MODELS1055.json');priorp=Path(mp['pinned1040_English_prior']['path']);assert sha(priorp)==mp['pinned1040_English_prior']['sha256'];paths.append(priorp)
 write(R/'PINS1060.json',dict(start_utc=START.isoformat(),files=[pin(p)for p in paths]+[pin(catp)],owned=['scripts/sa1060_*','results/short_anneal2_1060_20261105/','notes/SHORT_ANNEAL2_20261105.md','notes/pending/step1060_IDEAS_ROWS.md'],Eye_input_access='No read or hash before Stage5',workers=2,threads_per_worker=1,budget_machine_minutes=200,closeout_reserved_minutes=20))
 clock('stage0_complete',pools=pools)
if __name__=='__main__':main()
