import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from cl1031_sources import plant_text
from cl1031_nulls import null
from concurrent.futures import ThreadPoolExecutor
import shutil

def refresh():
 clock('stage4_freshness_delta');old=read(R/'RESERVATIONS1031.json');heads={};changes=[];mentions=[];used=[]
 def scan(x,path):
  if isinstance(x,dict):
   for k,v in x.items():
    low=k.lower()
    if low in['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit()and 56400<=int(v)<=56403:mentions.append(dict(path=str(path),book=int(v),role=x.get('role'),seed=x.get('seed')))
    if low.endswith('ids')and any(z in low for z in['used','reserved','book','source','gutenberg']):
     vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v]
     if any(str(a)in ['56400','56401','56402','56403']for a in vs):used.append(dict(path=str(path),field=k))
    scan(v,path)
  elif isinstance(x,list):
   for v in x:scan(v,path)
 for cs,head in old['heads'].items():
  c=Path(cs);new=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip();heads[cs]=new
  if new==head:continue
  names=subprocess.check_output(['git','diff','--name-only',head,new,'--','results'],cwd=c,text=True).splitlines()
  for rel in names:
   if not rel.endswith('.json')or'/generated/'in rel or any(z in rel.lower()for z in['jl964','longjob','long_job','/raw/','/truth/','/answers/']):continue
   if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(rel).name,re.I):continue
   p=c/rel
   if not p.exists():continue
   if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS|GATE',p.name,re.I):scan(read(p),p);changes.append(pin(p))
 # Also consume newly pushed source metadata in origin/main without checkout.
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();base=old['heads'][str(ROOT)]
 names=subprocess.check_output(['git','diff','--name-only',base,origin,'--','results'],text=True).splitlines()
 for rel in names:
  if not rel.endswith('.json')or'/generated/'in rel or any(z in rel.lower()for z in['jl964','longjob','long_job','/raw/','/truth/','/answers/']):continue
  if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(rel).name,re.I):continue
  if not re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS|GATE',Path(rel).name,re.I):continue
  raw=subprocess.check_output(['git','show',origin+':'+rel]);x=json.loads(raw);scan(x,rel);changes.append(dict(path='git:'+origin+':'+rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 initial=old['book_mentions'];allmentions=initial+mentions
 allowed=['cl_language_1027_','cl_census_anneal_1030_','cl_ladder_1031_']
 bad=[m for m in allmentions if 56400<=m['book']<=56403 and not any(s in m['path']for s in allowed)]
 if bad:
  write(R/'GATE_FRESHNESS1031.json',dict(status='BLOCKED_EXTERNAL_BOOK_COLLISION',collisions=bad,changed_metadata=changes,gate_plants_generated=0,reason='The fixed gate books have an external use/reservation that is not one of the owner-authorized1027/1030transfers.'))
  raise RuntimeError('EXTERNAL_GATE_BOOK_COLLISION')
 assert read(ROOT/'results/cl_census_anneal_1030_20261104/GATE1030.json')['owner_gate_calls']==0
 books=old['reserved_gate_books']
 for b in books:
  src=OG/f'books/A27_{b["book"]}.txt';assert sha(src)==b['normalized_sha256'];shutil.copyfile(src,G/f'books/A27_{b["book"]}.txt')
 write(R/'GATE_FRESHNESS1031.json',dict(status='PASS',initial_inventory=old['inventory'],changed_metadata=changes,heads=heads,origin_head=origin,transferred_books=books,gate_book_mentions=allmentions,gate_used_id_fields=used,collisions=bad,prior1030_gate_calls=0,exposed_books=[56404,56406,56407,56408],gate_plants_generated=0,seeds='10314xxxxx',qualification='All-lane committed reservation metadata plus pushed origin delta. Only1027/1030gate-only reservations transfer; source-only summaries that include reserved IDs are disclosed, not interpreted as actual plants. Separate evaluator files provide procedural separation only.'))
 clock('stage4_freshness_complete')

def freeze():
 clock('stage4_gate_freeze');fresh=read(R/'GATE_FRESHNESS1031.json');assert fresh['status']=='PASS';ladder=read(R/'LADDER1031.json');assert ladder['status']=='PASS';shape=ladder['r_star']['shape'];books=fresh['transferred_books']
 menu=read(H13/'generated/EYE_MENU_A27.json');entries=[e for e in menu['real']if e['eligible']]+menu['D1'];wrong=[random.Random(1031410000+i).sample(range(1534),2)for i in range(4)]
 protocol=dict(status='FROZEN_BEFORE_PLANTS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),binary=pin(G/'portfolio'),model=pin(H13/'generated/models/A27_order5.bin'),build=pin(R/'PORTFOLIO_BUILD1031.json'),source_law=pin(ROOT/'scripts/cl1031_sources.py'),physical=pin(ROOT/'scripts/clrt992_common.py'),books=books,seeds=[1031400000+i for i in range(4)],shape=shape,r_star=ladder['r_star'],cap_native_seconds=300,stage2_cap_native_seconds=240,portfolio_unchanged=True,limit=1,domain=531441,framing_metadata=read(R/'PINS1031.json')['framing_metadata'],null_sources=read(R/'CENSUS_PROTOCOL1031.json')['null_sources'],wrong_menu=pin(H13/'generated/EYE_MENU_A27.json'),wrong_menu_indices=wrong,null_seeds=[1031420000+i for i in range(4)],positive_rule='>=3/4 fresh plants: >=98%correct plus complete legal CL key; every message re-encrypts exactly, constructive certificate that all residual plaintext differences lie in ciphertext-equivalence class; exact text separately',negative_rule='All8wrong+4null negatives must emit zero complete keys/text; stronger than no readable text. Capped no-output calls UNKNOWN for exclusion.',order='all4positives finish before negatives; all16outputs sealed before evaluator answers read',one_gate_only=True,blinding='single-executor procedural answer separation, no OS/human blinding',eye_release='Only on gate PASS and Stage3survivors; nulls first, one frozen survivor queue,30machine minutes; remaining calls go to REQUEST_DRAFT_1031')
 write(R/'OWNER_GATE_PROTOCOL1031.json',protocol);calls=[]
 for i,b in enumerate(books):
  seed=protocol['seeds'][i];text,source=plant_text(b['book'],27,seed);rng=random.Random(seed+100);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q);cr=[t[:n]for t,n in zip(text,shape)];name=f'gate_positive{i}';write(G/f'{name}_packet.json',default(ct,cr));write(G/f'answers/{name}.json',dict(text=text,w=w,q=q,source=source));calls.append(dict(name=name,kind='positive',plant=i,seed=seed,packet=pin(G/f'{name}_packet.json'),answer=str(G/f'answers/{name}.json')))
  for j,index in enumerate(wrong[i]):
   name=f'gate_wrong{i}_{j}';wrongcr=[[ALPH.index(c)for c in s[:n]]for s,n in zip(entries[index]['prefixes'],shape)];assert wrongcr!=cr;write(G/f'{name}_packet.json',default(ct,wrongcr));calls.append(dict(name=name,kind='wrong',plant=i,seed=1031430000+10*i+j,menu_index=index,packet=pin(G/f'{name}_packet.json')))
  child,cert=null(ct,1031420000+i);name=f'gate_null{i}';write(G/f'{name}_certificate.json',cert);write(G/f'{name}_packet.json',default(child,cr));calls.append(dict(name=name,kind='null',plant=i,seed=1031440000+i,certificate=pin(G/f'{name}_certificate.json'),packet=pin(G/f'{name}_packet.json')))
 calls.sort(key=lambda r:r['kind']!='positive');write(R/'OWNER_GATE_INPUT_SEAL1031.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_solving=True,protocol=pin(R/'OWNER_GATE_PROTOCOL1031.json'),answer_commitments=[pin(c['answer'])for c in calls if c['kind']=='positive'],calls=calls));clock('stage4_gate_inputs_sealed',calls=16)

def run():
 clock('stage4_gate_start');f=read(R/'OWNER_GATE_PROTOCOL1031.json');assert sha(G/'portfolio')==f['binary']['sha256'];calls=read(R/'OWNER_GATE_INPUT_SEAL1031.json')['calls'];rows=[]
 def work(c):
  hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);print(c['name'],s['status'],s['survivor_count'],s['seconds'],flush=True);return dict(**c,summary=s)
 for group in [[c for c in calls if c['kind']=='positive'],[c for c in calls if c['kind']!='positive']]:
  with ThreadPoolExecutor(max_workers=2)as pool:rows.extend(pool.map(work,group))
 write(R/'OWNER_GATE_OUTPUT_SEAL1031.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[r['summary']['output']for r in rows]))
 grades=[]
 for c in rows:
  if c['kind']=='positive':g=grade(c)
  else:g=dict(**c,passed=c['summary']['hits']==0,emissions=c['summary']['hits'])
  grades.append(g)
 good=sum(g['passed']for g in grades if g['kind']=='positive');neg=sum(g['passed']for g in grades if g['kind']!='positive');passed=good>=3 and neg==12
 write(R/'GATE1031.json',dict(status='PASS'if passed else'FAIL',positive_passes=good,negative_passes=neg,grades=grades,owner_gate=True,one_gate=True));clock('stage4_gate_complete',positives=good,negatives=neg,passed=passed)
if __name__=='__main__':{'refresh':refresh,'freeze':freeze,'run':run}[sys.argv[1]]()
