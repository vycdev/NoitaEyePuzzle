import sys;sys.dont_write_bytecode=True
from cl1035_common import *
import urllib.request,unicodedata

def main():
 clock('stage0_validation')
 p=read(R/'PINS1035.json');score=read(ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json')
 assert score['rules']==p['score_sha256']
 helper=read(ROOT/'results/language_naming_1013_20261104/EYE_HELPERS1013.json')
 assert sha(ROOT/'scripts/lg1013_v3.py')==helper['readability_source_sha256']
 extras=[pin(ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json'),pin(ROOT/'scripts/lg1013_v3.py'),pin(ROOT/'results/finnish_wordstart_1009_20261104/PINS1009.json')]
 for x in helper['pins']:
  if 'lm27.npy'in x['path']or'text11.txt'in x['path']or'text84.txt'in x['path']:
   assert sha(x['path'])==x['sha256'];extras.append(pin(x['path']))
 p['files']+=extras;p['score_original_path_read']=False;p['score_provenance']='rules hash from committed1014SCORER metadata;1013copied equations and exact model/text pins verified;excluded original source path untouched';write(R/'PINS1035.json',p)
 f=read(R/'RESERVATIONS1035.json');used=set(read(G/'reservation_inventory.json')['ids']);books=[];attempts=[]
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();base=f['heads'][str(ROOT)];delta=[]
 def scan(x):
  if isinstance(x,dict):
   for k,v in x.items():
    low=k.lower()
    if low in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit():used.add(int(v))
    if low.endswith('ids')and any(z in low for z in ['used','reserved','book','source','gutenberg']):
     vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];used.update(int(z)for z in vs if str(z).isdigit())
    scan(v)
  elif isinstance(x,list):
   for v in x:scan(v)
  elif isinstance(x,str):
   for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:used.update(map(int,re.findall(pat,x)))
 for rel in subprocess.check_output(['git','diff','--name-only',base,origin,'--','results'],text=True).splitlines():
  if not rel.endswith('.json')or'/generated/'in rel or any(z in rel.lower()for z in ['jl964','joint_long_964','longjob','long_job','/raw/','/truth/','/answers/']):continue
  if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(rel).name,re.I):continue
  raw=subprocess.check_output(['git','show',origin+':'+rel]);x=json.loads(raw)
  if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS|GATE',Path(rel).name,re.I)or b'"used_ids"'in raw:
   scan(x);delta.append(dict(path='git:'+origin+':'+rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 write(R/'SOURCE_DELTA1035.json',dict(status='PASS',origin_head=origin,metadata=delta,union_ids=sorted(used)))
 for bid in f['reserved_ids']:
  assert bid not in used
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  try:
   raw=urllib.request.urlopen(url,timeout=30).read();text=raw.decode('utf-8-sig');header=text[:text.upper().find('*** START OF')]
   lang=re.search(r'^Language:\s*(.+)$',header,re.M);lang=lang.group(1).strip()if lang else'UNKNOWN'
   rawp=G/f'books/pg{bid}.txt';rawp.write_bytes(raw);attempts.append(dict(book=bid,url=url,language=lang,raw=pin(rawp)))
   if lang!='English':continue
   text=re.split(r'\*\*\* START OF[^\n]*\n',text,flags=re.I,maxsplit=1)[-1];text=re.split(r'\*\*\* END OF',text,flags=re.I,maxsplit=1)[0]
   text=unicodedata.normalize('NFKD',text.lower());text=''.join(c for c in text if not unicodedata.combining(c));text=re.sub('[^a-z ]',' ',text);text=re.sub(' +',' ',text).strip()
   assert len(text)>20000
   historical_hashes=set(read(G/'reservation_inventory.json')['hashes']);assert hashlib.sha256(text.encode()).hexdigest()not in historical_hashes and hashlib.sha256(text.replace(' ','').encode()).hexdigest()not in historical_hashes and hashlib.sha256(raw).hexdigest()not in historical_hashes
   np=G/f'books/A27_{bid}.txt';np.write_text(text);title=re.search(r'^Title:\s*(.+)$',header,re.M)
   books.append(dict(book=bid,title=title.group(1).strip()if title else'',url=url,role='fresh_gate_only',raw_sha256=sha(rawp),normalized_sha256=sha(np),collapsed_sha256=hashlib.sha256(text.replace(' ','').encode()).hexdigest(),characters=len(text)))
   if len(books)==4:break
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(books)==4,('FRESH_ENGLISH_FETCH',attempts)
 f.update(status='PASS_FOUR_FRESH_ENGLISH_RESERVED',reserved_gate_books=books,unused_candidate_ids=[x for x in f['reserved_ids']if x not in[b['book']for b in books]],source_fetch_attempts=attempts,gate_plants_generated=0);write(R/'RESERVATIONS1035.json',f)
 write(R/'PIN_VALIDATION1035.json',dict(status='PASS',readability_rules_hash=score['rules'],physical_and_inherited_pins_verified=True,supplement1009=extras[2],coverage_1009='source-only inherited1004pins,as1031',four_fresh_books=[b['book']for b in books],private_or_excluded_paths_read=False))
 clock('stage0_ready',fresh_books=[b['book']for b in books])
if __name__=='__main__':main()
