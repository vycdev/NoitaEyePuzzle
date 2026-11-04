import sys;sys.dont_write_bytecode=True
"""Conditional fresh synthetic full-domain pilot and one frozen owner gate."""
from cl1030_naming import *
from cl1030_sources import plant_text
from cl1030_nulls import null
from concurrent.futures import ThreadPoolExecutor
import urllib.request,xml.etree.ElementTree as E,unicodedata,shutil

def refresh():
 clock('stage5_freshness_refresh')
 old=read(R/'RESERVATIONS1030.json');inv=read(G/'reservation_inventory.json');ids=set(inv['ids']);hashes=set(inv['hashes']);changes=[];mentions=[];heads={}
 def scan(x,path):
  if isinstance(x,dict):
   for k,v in x.items():
    low=k.lower()
    if low in['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit():
     ids.add(int(v))
     if 56400<=int(v)<=56403:mentions.append(dict(path=str(path),book=int(v),role=x.get('role'),seed=x.get('seed')))
    if low.endswith('ids')and any(z in low for z in['used','reserved','book','source','gutenberg']):
     vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];ids.update(int(z)for z in vs if str(z).isdigit())
    scan(v,path)
  elif isinstance(x,list):
   for v in x:scan(v,path)
  elif isinstance(x,str):
   if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
 for cs,head in old['heads'].items():
  c=Path(cs);new=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip();heads[cs]=new
  if new==head:continue
  names=subprocess.check_output(['git','diff','--name-only',head,new,'--','results'],cwd=c,text=True).splitlines()
  for rel in names:
   if not rel.endswith('.json')or'/generated/'in rel or any(z in rel.lower()for z in['jl964','longjob','long_job','/raw/','/truth/','/answers/'])or rel.startswith('results/cl_census_anneal_1030_'):continue
   if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(rel).name,re.I):continue
   p=c/rel
   if not p.exists():continue
   x=read(p)
   if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS',p.name,re.I)or'used_ids'in p.read_text()or'reserved_or_used_book_ids'in p.read_text():scan(x,p);changes.append(pin(p))
 bad=[x for x in mentions if x['book']in[56400,56401,56402,56403]and'cl_language_1027_'not in x['path']]
 assert not bad,('GATE_BOOK_COLLISION',bad)
 books=[];rejected=[]
 for bid in range(56407,56650):
  if bid in ids:continue
  try:
   meta=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/{bid}.rdf',timeout=15).read();doc=E.fromstring(meta);langs=[z.text for z in doc.findall('.//{http://purl.org/dc/terms/}language//{http://www.w3.org/1999/02/22-rdf-syntax-ns#}value')]
   if'en'not in langs:continue
   raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=15).read();t=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',t,re.I);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',t,re.I);t=t[start.end()if start else 0:end.start()if end else len(t)];norm=''.join(c for c in unicodedata.normalize('NFC',t.lower())if c in ALPH);collapsed=' '.join(norm.split());hs=[hashlib.sha256(v).hexdigest()for v in[raw,norm.encode(),collapsed.encode()]]
   if len(norm)<20000 or any(h in hashes for h in hs):rejected.append(bid);continue
   (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm);books.append(dict(book=bid,role='fresh_full_domain_pilot',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],title=doc.find('.//{http://purl.org/dc/terms/}title').text,url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'));ids.add(bid);hashes.update(hs)
   if len(books)==2:break
  except Exception as e:rejected.append(dict(book=bid,error=str(e)))
 assert len(books)==2,'PUBLIC_SOURCE_TIME_OR_AVAILABILITY_BLOCKER'
 for b in old['reserved_gate_books']:
  bid=b['book'];src=OG/f'books/A27_{bid}.txt';assert sha(src)==b['normalized_sha256'];shutil.copyfile(src,G/f'books/A27_{bid}.txt')
 write(R/'STAGE5_FRESHNESS1030.json',dict(status='PASS',initial_inventory=pin(G/'reservation_inventory.json'),changed_metadata=changes,heads=heads,transferred_gate_books=old['reserved_gate_books'],gate_book_collisions=bad,pilot_books=books,rejected=rejected,gate_plants_generated=0,full_domain_pilot_plants_generated=0,seeds='10305xxxxx',used_ids=sorted(ids),rule='Initial all-lane committed audit plus changed committed metadata since saved heads; gate-only1027reservations transfer; no actual plant mention of transferred books'))

def frozen(which):
 clock('stage5_'+which+'_freeze')
 assert read(R/'POWER1030.json')['status']=='PASS'
 if which=='gate':assert read(R/'FULL_DOMAIN_PILOT1030.json')['status']=='PASS'
 fresh=read(R/'STAGE5_FRESHNESS1030.json');books=fresh['pilot_books']if which=='full'else fresh['transferred_gate_books'];base=1030500000 if which=='full'else 1030510000
 menu=read(H13/'generated/EYE_MENU_A27.json');entries=[e for e in menu['real']if e['eligible']]+menu['D1']
 wrong=[random.Random(1030520000+i).sample(range(1534),2)for i in range(4)]if which=='gate'else[]
 protocol=dict(status='FROZEN_BEFORE_PLANTS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),which=which,arm=2,binary=pin(G/'anneal_engine'),model=pin(H13/'generated/models/A27_order5.bin'),full_keyword_domain=531441,shape=SHAPE,cap_native_seconds=300,limit=1,books=books,seeds=[base+i for i in range(len(books))],wrong_menu_indices=wrong,null_seeds=[1030530000+i for i in range(4)]if which=='gate'else[],source_law=pin(ROOT/'scripts/cl1030_sources.py'),physical=pin(ROOT/'scripts/clrt992_common.py'),positive_rule='>=98% correct plus complete legal key and exact nine-body physical re-encryption; every residual certified constructively by this exact equal-ciphertext legal key; exact plaintext separately',required='2/2'if which=='full'else'>=3/4',negative_rule='Every one of8wrong+4null controls must emit zero keys/text within the frozen300s budget. Any emission fails this stronger no-output readability check. Capped no-output controls remain UNKNOWN for exclusion, not readable outputs.',order='all positives first, then wrong and null negatives; seal every output before evaluator answer read',blinding='Procedural single-executor separate answer files, not OS/human isolation',eye='Only Stage2survivors after a gate pass, their frozen nulls first, maximum40machine minutes. Zero survivors means an empty, completed queue with no fitting calls.',one_gate_only=True)
 write(R/('FULL_DOMAIN_PROTOCOL1030.json'if which=='full'else'OWNER_GATE_PROTOCOL1030.json'),protocol)
 # Protocol is written before any source windows, keys or ciphertext plants.
 calls=[]
 for i,b in enumerate(books):
  seed=base+i;text,source=plant_text(b['book'],27,seed);rng=random.Random(seed+100);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q);cr=[b[:n]for b,n in zip(text,SHAPE)];name=f'{which}_positive{i}';p=default(ct,cr);p.update(cap=300,limit=1);write(G/f'{name}_packet.json',p);write(G/f'answers/{name}.json',dict(text=text,w=w,q=q,source=source));calls.append(dict(name=name,kind='positive',plant=i,seed=seed,packet=pin(G/f'{name}_packet.json')))
  if which=='gate':
   for j,index in enumerate(wrong[i]):
    name=f'gate_wrong{i}_{j}';wrongcr=[[ALPH.index(c)for c in s]for s in entries[index]['prefixes']];assert wrongcr!=cr;write(G/f'{name}_packet.json',default(ct,wrongcr));calls.append(dict(name=name,kind='wrong',plant=i,seed=1030540000+10*i+j,menu_index=index,packet=pin(G/f'{name}_packet.json')))
   child,cert=null(ct,1030530000+i);name=f'gate_null{i}';write(G/f'{name}_certificate.json',cert);write(G/f'{name}_packet.json',default(child,cr));calls.append(dict(name=name,kind='null',plant=i,seed=1030550000+i,certificate=pin(G/f'{name}_certificate.json'),packet=pin(G/f'{name}_packet.json')))
 calls.sort(key=lambda r:r['kind']!='positive');write(R/('FULL_DOMAIN_INPUT_SEAL1030.json'if which=='full'else'OWNER_GATE_INPUT_SEAL1030.json'),dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_solving=True,answer_commitments=[pin(G/f'answers/{r["name"]}.json')for r in calls if r['kind']=='positive'],protocol=pin(R/('FULL_DOMAIN_PROTOCOL1030.json'if which=='full'else'OWNER_GATE_PROTOCOL1030.json')),calls=calls))
 clock('stage5_'+which+'_inputs_sealed',calls=len(calls))

def run(which):
 clock('stage5_'+which+'_start');seal=read(R/('FULL_DOMAIN_INPUT_SEAL1030.json'if which=='full'else'OWNER_GATE_INPUT_SEAL1030.json'));rows=[]
 def work(c):
  p=read(c['packet']['path']);hs,s=naming(c['name'],p,2,True,c['seed']);print(c['name'],s['status'],s['hits'],round(s['seconds'],3),flush=True);return dict(**c,summary=s)
 for group in[[r for r in seal['calls']if r['kind']=='positive'],[r for r in seal['calls']if r['kind']!='positive']]:
  with ThreadPoolExecutor(max_workers=2)as pool:rows.extend(pool.map(work,group))
 outseal=R/('FULL_DOMAIN_OUTPUT_SEAL1030.json'if which=='full'else'OWNER_GATE_OUTPUT_SEAL1030.json');write(outseal,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[r['summary']['output']for r in rows]))
 grades=[]
 for r in rows:
  p=read(r['packet']['path']);out=[json.loads(v)for v in Path(r['summary']['output']['path']).read_text().splitlines()][:-1];correct=0;valid=False
  if r['kind']=='positive':
   ans=read(G/f'answers/{r["name"]}.json');truth=ans['text']
   for h in out:
    text=decode(p['ct'],h['w'],h['q']);assert text==h['text']and encrypt(text,h['w'],h['q'])==p['ct'];assert sorted(h['q'])==list(range(83));correct=max(correct,sum(a==b for x,y in zip(text,truth)for a,b in zip(x,y)));valid=True
   passed=correct>=math.ceil(.98*1027)and valid
  else:passed=not out and r['summary']['status']in['EMPTY','UNKNOWN']
  grades.append(dict(**r,correct=correct,accuracy=correct/1027 if r['kind']=='positive'else None,passed=passed,emissions=len(out),exact=correct==1027 if r['kind']=='positive'else None,residual_certificate='Complete legal keyword/card permutation and independent physical equal-ciphertext replay'if valid else None))
 positives=[r for r in grades if r['kind']=='positive'];neg=[r for r in grades if r['kind']!='positive'];good=sum(r['passed']for r in positives);passed=good>=(2 if which=='full'else 3)and all(r['passed']for r in neg)
 write(R/('FULL_DOMAIN_PILOT1030.json'if which=='full'else'GATE1030.json'),dict(status='PASS'if passed else'FAIL',which=which,arm=2,positive_passes=good,positive_total=len(positives),negative_total=len(neg),negative_passes=sum(r['passed']for r in neg),grades=grades,output_seal=pin(outseal),fresh=True,owner_gate=which=='gate',physical_certification=True))
 clock('stage5_'+which+'_complete',positive_passes=good,negative_passes=sum(r['passed']for r in neg),passed=passed)
if __name__=='__main__':
 action=sys.argv[1]
 if action=='refresh':refresh()
 elif action=='freeze':frozen(sys.argv[2])
 else:run(sys.argv[2])
