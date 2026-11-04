import sys;sys.dont_write_bytecode=True
from cl1035_calls import *
from cl1035_sources import plant_text
from cl1035_nulls import null
from concurrent.futures import ThreadPoolExecutor
import shutil

def refresh():
 clock('stage3_freshness_delta');f=read(R/'RESERVATIONS1035.json');books=f['reserved_gate_books'];ids={b['book']for b in books};hits=[];delta=[]
 def scan(x,path):
  if isinstance(x,dict):
   for k,v in x.items():
    low=k.lower()
    if low in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit()and int(v)in ids:hits.append(dict(path=path,field=k,book=int(v)))
    if low.endswith('ids')and any(z in low for z in ['used','reserved','book','source','gutenberg']):
     vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v]
     for bid in ids:
      if str(bid)in map(str,vs):hits.append(dict(path=path,field=k,book=bid))
    scan(v,path)
  elif isinstance(x,list):
   for v in x:scan(v,path)
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 scopes=[(Path(c),head,None)for c,head in f['heads'].items()]+[(ROOT,read(R/'SOURCE_DELTA1035.json')['origin_head'],origin)]
 for clone,old,ref in scopes:
  new=ref or subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip()
  for rel in subprocess.check_output(['git','diff','--name-only',old,new,'--','results'],cwd=clone,text=True).splitlines():
   if not rel.endswith('.json')or'/generated/'in rel or any(z in rel.lower()for z in ['jl964','joint_long_964','longjob','long_job','/raw/','/truth/','/answers/','cl_short_1035_']):continue
   if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(rel).name,re.I):continue
   try:raw=subprocess.check_output(['git','show',new+':'+rel],cwd=clone,stderr=subprocess.DEVNULL);x=json.loads(raw)
   except(subprocess.CalledProcessError,ValueError):continue
   if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS|GATE',Path(rel).name,re.I)or b'"used_ids"'in raw:
    path='git:'+str(clone)+':'+new+':'+rel;scan(x,path);delta.append(dict(path=path,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 for b in books:assert sha(G/f'books/A27_{b["book"]}.txt')==b['normalized_sha256']
 write(R/'GATE_FRESHNESS1035.json',dict(status='PASS'if not hits else'BOOK_COLLISION_STOP',collisions=hits,changed_metadata=delta,origin_head=origin,books=books,gate_plants_generated=0))
 assert not hits,('EXTERNAL_SOURCE_COLLISION',hits)
 clock('stage3_freshness_complete')

def freeze():
 clock('stage3_gate_freeze');fresh=read(R/'GATE_FRESHNESS1035.json');assert fresh['status']=='PASS';ladder=read(R/'LADDER1035.json');assert ladder['status']=='PASS';shape=ladder['shape'];books=fresh['books']
 menu=read(H13/'generated/EYE_MENU_A27.json');entries=[e for e in menu['real']if e['eligible']]+menu['D1'];wrong=[random.Random(1035410000+i).sample(range(1534),2)for i in range(4)]
 protocol=dict(status='FROZEN_BEFORE_PLANTS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),binary=pin(G/'portfolio'),model=pin(H13/'generated/models/A27_order5.bin'),build=pin(R/'REPAIR_BUILD1035.json'),source_law=pin(ROOT/'scripts/cl1035_sources.py'),physical=pin(ROOT/'scripts/clrt992_common.py'),books=books,seeds=[1035400000+i for i in range(4)],shape=shape,r_star=dict(rung=ladder['rung'],shape=shape),cap_native_seconds=300,stage2_cap_native_seconds=240,portfolio_unchanged=True,limit=1,domain=531441,framing_metadata=read(R/'PINS1035.json')['framing_metadata'],null_sources=read(R/'CENSUS_PROTOCOL1035.json')['null_sources'],wrong_menu=pin(H13/'generated/EYE_MENU_A27.json'),wrong_menu_indices=wrong,null_seeds=[1035420000+i for i in range(4)],positive_rule='>=3/4 fresh plants: >=98%correct plus complete legal CL key; every message re-encrypts exactly, constructive certificate that all residual plaintext differences lie in ciphertext-equivalence class; exact text separately',negative_rule='All8wrong+4null negatives must emit zero complete keys/text; stronger than no readable text. Capped no-output calls UNKNOWN for exclusion.',order='all4positives finish before negatives; all16outputs sealed before evaluator answers read',one_gate_only=True,blinding='single-executor procedural answer separation, no OS/human blinding',eye_release='Only on gate PASS and Stage1survivors; nulls first, one frozen survivor queue,40machine minutes; remaining calls go to REQUEST_DRAFT_1035')
 write(R/'OWNER_GATE_PROTOCOL1035.json',protocol);calls=[]
 for i,b in enumerate(books):
  seed=protocol['seeds'][i];text,source=plant_text(b['book'],27,seed);rng=random.Random(seed+100);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q);cr=[t[:n]for t,n in zip(text,shape)];name=f'gate_positive{i}';write(G/f'{name}_packet.json',default(ct,cr));write(G/f'answers/{name}.json',dict(text=text,w=w,q=q,source=source));calls.append(dict(name=name,kind='positive',plant=i,seed=seed,packet=pin(G/f'{name}_packet.json'),answer=str(G/f'answers/{name}.json')))
  for j,index in enumerate(wrong[i]):
   name=f'gate_wrong{i}_{j}';wrongcr=[[ALPH.index(c)for c in s[:n]]for s,n in zip(entries[index]['prefixes'],shape)];assert wrongcr!=cr;write(G/f'{name}_packet.json',default(ct,wrongcr));calls.append(dict(name=name,kind='wrong',plant=i,seed=1035430000+10*i+j,menu_index=index,packet=pin(G/f'{name}_packet.json')))
  child,cert=null(ct,1035420000+i);name=f'gate_null{i}';write(G/f'{name}_certificate.json',cert);write(G/f'{name}_packet.json',default(child,cr));calls.append(dict(name=name,kind='null',plant=i,seed=1035440000+i,certificate=pin(G/f'{name}_certificate.json'),packet=pin(G/f'{name}_packet.json')))
 calls.sort(key=lambda r:r['kind']!='positive');write(R/'GATE_SOURCE_USAGE1035.json',dict(used_ids=[b['book']for b in books],gate_plants_generated=4));write(R/'OWNER_GATE_INPUT_SEAL1035.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_solving=True,protocol=pin(R/'OWNER_GATE_PROTOCOL1035.json'),answer_commitments=[pin(c['answer'])for c in calls if c['kind']=='positive'],calls=calls));clock('stage3_gate_inputs_sealed',calls=16)

def run():
 clock('stage3_gate_start');f=read(R/'OWNER_GATE_PROTOCOL1035.json');assert sha(G/'portfolio')==f['binary']['sha256'];calls=read(R/'OWNER_GATE_INPUT_SEAL1035.json')['calls'];rows=[]
 def work(c):
  hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);print(c['name'],s['status'],s['survivor_count'],s['seconds'],flush=True);return dict(**c,summary=s)
 for group in [[c for c in calls if c['kind']=='positive'],[c for c in calls if c['kind']!='positive']]:
  with ThreadPoolExecutor(max_workers=2)as pool:rows.extend(pool.map(work,group))
 write(R/'OWNER_GATE_OUTPUT_SEAL1035.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[r['summary']['output']for r in rows]))
 grades=[]
 for c in rows:
  if c['kind']=='positive':g=grade(c)
  else:g=dict(**c,passed=c['summary']['hits']==0,emissions=c['summary']['hits'])
  grades.append(g)
 good=sum(g['passed']for g in grades if g['kind']=='positive');neg=sum(g['passed']for g in grades if g['kind']!='positive');passed=good>=3 and neg==12
 write(R/'GATE1035.json',dict(status='PASS'if passed else'FAIL',positive_passes=good,negative_passes=neg,grades=grades,owner_gate=True,one_gate=True));clock('stage3_gate_complete',positives=good,negatives=neg,passed=passed)
if __name__=='__main__':{'refresh':refresh,'freeze':freeze,'run':run}[sys.argv[1]]()
