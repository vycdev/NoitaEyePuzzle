from cg1027_common import *
clock('stage0_start')
assets=[ROOT/'scripts/lfn981_engine.cpp',H981/'engine',ROOT/'scripts/clrt992_engine.cpp',H992/'engine',ROOT/'scripts/clrt992_common.py',ROOT/'scripts/tq1011_certificate.py',ROOT/'scripts/efrt959_nulls.py',ROOT/'scripts/a27_eye947_null759.cpp',ROOT/'scripts/a27_eye947_detect759.cpp',L3/'scripts/lg1013_engine.cpp',L3/'scripts/hy1019_engine.cpp',L1/'scripts/rt1023_engine.cpp',H13/'MODELS1013.json',H19/'EYE_A27.json',H13/'generated/EYE_MENU_A27.json']+[H13/f'generated/models/A{a}_order5.bin'for a in [27,30]]
pins=[pin(p)for p in assets]
# Re-run one fully exposed historical complete-text case on independent 992.
p=historical(H981/'inputs/whole0.in');d=[p['n'],p['a'],len(p['ct']),30,100000,0]
a=read(H981/'answers/whole0.json')
for v in a['w']:d += [1,v]
d+=p['q']
for c,r in zip(p['ct'],p['cr']):d += [len(c),len(r),*c,*r]
ip=G/'inputs/replay992.in';op=G/'outputs/replay992.jsonl';ip.write_text(' '.join(map(str,d))+'\n')
with ip.open()as fi,op.open('w')as fo:subprocess.run([str(H992/'engine')],stdin=fi,stdout=fo,check=True,timeout=35)
rows=[json.loads(x)for x in op.read_text().splitlines()];assert any(x.get('keyword')==a['w']and x.get('q')==a['q']for x in rows[:-1]);assert decode(p['ct'],a['w'],a['q'])==a['source']['plaintext']
write(R/'PINS1027.json',dict(start_utc=START.isoformat(),files=pins,replay=dict(input=pin(ip),output=pin(op),exact=True,credit=False),commits={f:subprocess.check_output(['git','log','-1','--format=%H','--',f],text=True).strip()for f in ['scripts/lfn981_engine.cpp','scripts/clrt992_engine.cpp']},eye_packet_read=False))
# Explicit metadata allowlist, never opening raw Eye/answer files or long-job paths.
ids=set();hs=set();inventory=[];fields=[]
def scan(x,path):
 if isinstance(x,dict):
  for k,v in x.items():
   if k.lower()in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit():ids.add(int(v))
   if k.lower().endswith('ids')and any(z in k.lower()for z in ['used','reserved','book','source','gutenberg']):
    vals=v if isinstance(v,list)else list(v)if isinstance(v,dict)else [v];ids.update(int(z)for z in vals if str(z).isdigit());fields.append(dict(path=str(path),field=k))
   scan(v,path)
 elif isinstance(x,list):
  for v in x:scan(v,path)
 elif isinstance(x,str):
  if re.fullmatch('[0-9a-f]{64}',x):hs.add(x)
  for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:ids.update(map(int,re.findall(pat,x)))
clones=[L1]+[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]
for clone in clones:
 if not (clone/'.git').exists():continue
 tracked=subprocess.check_output(['git','ls-files','-z','results'],cwd=clone,text=True).split('\0')
 allow=[s for s in tracked if s.endswith('.json')and '/generated/'not in s and re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS',Path(s).name,re.I)and not any(z in s.lower()for z in ['jl964','longjob','long_job'])and not s.startswith('results/cl_language_1027_')]
 for rel in allow:
  path=clone/rel
  if path.exists():scan(read(path),path);inventory.append(pin(path))
write(G/'reservation_inventory.json',dict(files=inventory,ids=sorted(ids),hashes=sorted(hs),explicit_fields=fields))
# Six deterministic unused IDs; confirm language and three hashes before reservation.
import urllib.request,xml.etree.ElementTree as E,unicodedata
books=[];rejections=[]
for book in range(56400,56600):
 if book in ids:continue
 try:
  meta=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/{book}.rdf',timeout=15).read();r=E.fromstring(meta);langs=[z.text for z in r.findall('.//{http://purl.org/dc/terms/}language//{http://www.w3.org/1999/02/22-rdf-syntax-ns#}value')]
  if 'en'not in langs:continue
  raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt',timeout=15).read();text=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,re.I);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text,re.I);text=text[start.end()if start else 0:end.start()if end else len(text)];text=''.join(c for c in unicodedata.normalize('NFC',text.lower())if c in ALPH);collapsed=' '.join(text.split());hashes=[hashlib.sha256(v).hexdigest()for v in [raw,text.encode(),collapsed.encode()]]
  if len(text)<20000 or any(h in hs for h in hashes):rejections.append(book);continue
  (G/f'books/pg{book}.txt').write_bytes(raw);(G/f'books/A27_{book}.txt').write_text(text);books.append(dict(book=book,role='gate'if len(books)<4 else'power',raw_sha256=hashes[0],normalized_sha256=hashes[1],collapsed_sha256=hashes[2],title=r.find('.//{http://purl.org/dc/terms/}title').text,url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'))
  if len(books)==6:break
 except Exception as e:rejections.append(dict(book=book,error=str(e)))
assert len(books)==6
write(R/'RESERVATIONS1027.json',dict(status='PASS',books=books,used_ids=sorted(ids),manifests=len(inventory),explicit_fields=len(fields),inventory=pin(G/'reservation_inventory.json'),rejections=rejections,all_lane_clones=True,metadata_allowlist_rule='Committed reservation/source/book/freshness/model/corpus JSON manifests; inherited explicit used_ids fields recursively consumed',seeds='1027xxxxxx',eye_null_seeds=[1027900000+i for i in range(4)]))
clock('stage0_complete',manifests=len(inventory),books=[b['book']for b in books])
