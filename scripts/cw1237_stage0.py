"""Exact administrative pins and source/seed reservations before plants."""
from cw1237_common import *
import html,unicodedata,urllib.request
from urllib.parse import quote
from html.parser import HTMLParser

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def audit():
 inherited=read(ROOT/'generated/cb1236/reservation_audit.json');nums=set(inherited['numeric_IDs']);strings=set(inherited['exact_strings']);titles=set(inherited['normalized_titles']);seeds=set(inherited['seeds']);intervals=inherited['seed_intervals'];meta=[];old={x['path']:x for x in inherited['metadata']+inherited['inherited_only_prohibited_metadata']};forbidden=('tk1234','tckey_1234','m111_1233','marathon111_1233')
 paths=[p for p in subprocess.check_output(['git','ls-files','-z'],text=True).split('\0')if p and Path(p).name.upper().startswith('RESERVATION') and not p.startswith('scratch/')]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   if len(x)==2 and all(type(a)==int for a in x)and 100000<x[0]<=x[1]:intervals.append(x)
   for a in x:visit(a,k)
  elif type(x)==int:
   seeds.add(x)
   if 0<x<100000:nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in k.lower():titles.add(norm(x))
   nums.update(int(t)for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',x))
   if 'seed'in k.lower():seeds.update(int(t)for t in re.findall(r'(?<!\d)\d{6,}(?!\d)',x))
 for p in sorted(paths):
  if any(s in p for s in forbidden):assert p in old;meta.append(old[p]|dict(inherited_only=True));continue
  raw=(ROOT/p).read_bytes()
  try:visit(json.loads(raw))
  except (ValueError,UnicodeError):
   txt=raw.decode();strings.update(re.findall(r'WS:[^\s"<>]+|(?i:PG)\d+|https?://[^\s"<>]+',txt));nums.update(int(t)for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',txt))
  meta.append(pin(ROOT/p))
 out=dict(numeric_IDs=sorted(nums),exact_strings=sorted(strings),normalized_titles=sorted(titles),seeds=sorted(seeds),seed_intervals=intervals,metadata=meta,inherited=pin(ROOT/'generated/cb1236/reservation_audit.json'),match_rule='Full exact provider IDs and normalized full title tokens; prohibited reservation metadata inherited only, no prohibited path opened.')
 write(G/'reservation_audit.json',out);return out
# HTML parser is copied by AST from the public-source parser, not a scientific decoder.
defs(ROOT/'scripts/tk1229_source_fix.py',{'Text'},globals())
class ParagraphText(Text):
 def handle_starttag(self,tag,attrs):
  super().handle_starttag(tag,attrs)
  if self.depth and self.out and self.out[-1]=='\n':self.out[-1]='\n\n'if tag in('p','li','tr','h1','h2','h3')else' '
 def handle_data(self,s):
  if self.depth and not self.skip:self.out.append(s.replace('\n',' '))
def get(url):return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Noita public puzzle research)'}),timeout=20).read()
def sources(au):
 books=[];attempts=[];nums=set(au['numeric_IDs']);ss=set(au['exact_strings']);titles=set(au['normalized_titles'])
 for bid in range(75480,76000):
  if sum(b['language']=='EN'for b in books)>=4:break
  if bid in nums:continue
  assert clock('stage0_EN')<840
  try:
   p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p.write_bytes(get(url));raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z;head=raw[:a.start()];title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in titles;assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';body=raw[a.end():z.start()];assert len(body)>30000;bp=G/f'books/PG{bid}.body.txt';bp.write_text(body);books.append(dict(book=bid,title=title,language='EN',raw=pin(p),body=pin(bp),url=url));print('EN',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
 # New Finnish law pages are public prose; starts use block-tag paragraphs.
 url='https://fi.wikisource.org/w/api.php?action=query&list=allpages&apprefix=Laki&aplimit=500&format=json';index=get(url);(G/'books/FI_index.json').write_bytes(index);candidates=[x['title']for x in json.loads(index)['query']['allpages']]
 for title in candidates:
  if sum(b['language']=='FI'for b in books)>=4:break
  bid='WS:fi:'+title.replace(' ','_');url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'))
  if bid in ss or url in ss or norm(title)in titles:continue
  assert clock('stage0_FI')<840
  try:
   raw=get(url);stem=f'FI{sum(b["language"]=="FI"for b in books)}';rp=G/f'books/{stem}.html';rp.write_bytes(raw);s=raw.decode();pg={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',s)};assert not pg&nums
   pp=ParagraphText();pp.feed(s);body=html.unescape(''.join(pp.out));cnt=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>5000 and cnt['ja']>=5 and cnt['ja']>4*(cnt['och']+1);bp=G/f'books/{stem}.body.txt';bp.write_text(body);books.append(dict(book=bid,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),language_counts={k:cnt[k]for k in('ja','on','että','och')},gutenberg_cross_references=sorted(pg)));print('FI',title,len(body),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=repr(e)))
 assert len(books)==8,'4EN4FI_REQUIRED'
 for lang in('EN','FI'):
  for i,b in enumerate(x for x in books if x['language']==lang):b['half']='SWAP'if i<2 else'M1_6_FALLBACK'
 dump('SOURCES1237',dict(utc=utc(),books=books,attempts=attempts,source_boundaries='English blank-line paragraphs and sentence punctuation; Finnish HTML block-tag paragraphs and sentence punctuation. No hard-wrapped source newline as paragraph boundary.'))
 return books

def main():
 setup();clock('stage0');free=disk('stage0');status=job_status('stage0');au=audit();rng=[612370000000,612379999999];assert not any(rng[0]<=s<=rng[1]for s in au['seeds']);assert all(rng[1]<a or b<rng[0]for a,b in au['seed_intervals']);books=sources(au)
 frozen=read(ROOT/'results/cribrecap_1235_20261109/FREEZE_TRANSPORT1235.json');pins=[]
 for e in frozen['pins']+[frozen['gate']]:assert pin(ROOT/e['path'])==e;pins.append(e)
 extra=['results/cribbank2_1236_20261109/TRANSPORT_HASHES1236.json','results/cribrecap_1235_20261109/FREEZE_TRANSPORT1235.json','results/cribbank2_1236_20261109/BANK1236_SP.json','results/cribbank2_1236_20261109/DECOYS1236_SP.json','results/cribbank2_1236_20261109/FREEZE_BANK1236_SP.json','results/marathon104_1193_20261108/BANK1193.jsonl','results/marathon104_1193_20261108/DECOYS1193.jsonl']
 for p in extra:pins.append(pin(ROOT/p))
 s3='results/coreskel3_1225_20261109/SKELETON1225.json';raw=subprocess.check_output(['git','show','02816852c:'+s3]);assert raw==(ROOT/s3).read_bytes();pins.append(pin(ROOT/s3));write(G/'S3.json',json.loads(raw));assert pin(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')['sha256']==RULE
 # Exact frozen Eye and four1226structural parents; read-only lane2 commitments.
 lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');ep=lane/'generated/cg1226/inputs/Eye_SWAP_REGISTER83__V_FREE_TRANSPORT1.json';targets=[pin(ep)]+[pin(lane/f'generated/sh1223/inputs/parent{i}.json')for i in range(4)]
 assert targets[0]==read(ROOT/extra[0])['checks'][0]['source']
 dump('PINS1237',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,targets=targets,host=frozen['host'],S3_revision='02816852c',A27_v3_SHA=RULE,free_bytes=free,job=status,workers=1))
 dump('RESERVATIONS1237',dict(utc=utc(),sources=books,reserved_seed_interval=rng,seeds=dict(sanity=612370000000,stage2=list(range(612370000010,612370000014)),stage5=list(range(612370000100,612370000108)),source_draw=[612371000000,612371999999],decoy=[612372000000,612372999999]),audit=pin(G/'reservation_audit.json'),metadata=au['metadata'],exact_tokens=True,source_ID_and_title_disjoint=True,seed_intervals_disjoint=True,no_plants=True))
 (ROOT/'notes/CRIBSWAP_20261109.md').write_text('# CRIBSWAP — step1237, lane3\n\nNo readable Eye text appeared.\n\nStart '+START.isoformat()+'; deadline '+DEADLINE.isoformat()+'. UTC elapsed is charged as awake time on the nonsleeping Mac. One numerical worker, all owned bulk under generated/cw1237. Stage0 pins and reservations are pushed before plants.\n')
 dump('STAGE0_1237',dict(utc=utc(),seconds=clock('stage0_done'),job=status,free_bytes=free,sources=8,reservation_files=len(au['metadata']),no_plants=True));checkpoint('stage0 pins and4EN4FI source seed reservations before plants')
if __name__=='__main__':main()
