from s3c1230_common import *
import urllib.request,html,unicodedata
from html.parser import HTMLParser
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1230'}),timeout=25).read())
 return p.read_text(encoding='utf-8-sig')
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
  if t in ('p','div','br','h1','h2','li'):self.parts.append(' ')
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
  if t in ('p','div','li'):self.parts.append('\n')
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def main():
 clock('stage0',True);pins=[]
 groups=[('02816852c',['results/coreskel3_1225_20261109/SKELETON1225.json','scripts/ck1225_skeleton.py']),('e7c6519ac',['scripts/cg1226_'+x for x in ['common.py','transport.py','models.py','transport_root.py','transport_solver.py','gate.py','readability.py','transport_replay.cpp']]+['results/contgate_1226_20261109/'+x+'.json'for x in ['PINS1226','READABILITY1226','GATE1226_SWAP_REGISTER83__V_FREE_TRANSPORT1','FREEZE1226_SWAP_REGISTER83__V_FREE_TRANSPORT1','EYE1226_SWAP_REGISTER83__V_FREE_TRANSPORT1','SCHEDULER1226']]+['results/s2chost_1223_20261109/'+x+'.json'for x in ['PARENTS1223','FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1']+['ROUND1223_'+str(j)for j in range(1,10)]+['ROUND_FREEZE1223_'+str(j)for j in range(1,10)]]),('a7d00cb3c',['scripts/nc1227_'+x for x in ['engine.py','plants.py','common.py','certificates.py']])]
 for commit,paths in groups:
  for p in paths:
   raw=object_bytes(commit,p);assert hashlib.sha256(raw).hexdigest()==pin(ROOT/p)['sha256'],p;pins.append(dict(commit=commit,**pin(ROOT/p)))
 old=read(ROOT/'results/contgate_1226_20261109/FREEZE1226_SWAP_REGISTER83__V_FREE_TRANSPORT1.json')
 dump('PINS1230',dict(utc=utc(),pins=pins,hosts=hosts(),Eye=old['Eye_input'],parents=read(ROOT/'results/s2chost_1223_20261109/PARENTS1223.json'),Eye_bytes_read=False,owned=['scripts/s3c1230_*','results/s3cont_1230_20261109/','generated/s3c1230/','notes/S3CONT_20261109.md','notes/REQUEST_DRAFT_1230.md','notes/pending/step1230_IDEAS_ROWS.md']))
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();paths=[p for p in names if p.startswith('results/')and 'RESERVATION'in Path(p).name.upper()and p.endswith('.json')]
 nums=set();strings=set();titles=set();meta=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   for a in x:visit(a,k)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in k.lower():titles.add(norm(x))
   for v in re.findall(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(v))
  elif type(x)==int and 0<x<100000:nums.add(x)
 for p in paths:
  raw=object_bytes(commit,p);visit(json.loads(raw));meta.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_audit.json',dict(nums=sorted(nums),strings=sorted(strings),titles=sorted(titles)))
 res=dict(utc=utc(),through_commit=commit,metadata=meta,selected=[],seed_range=[1230000000000,1230009999999],freshness='Every committed RESERVATIONS file; exact IDs, provider URLs, normalized titles and Gutenberg cross-references checked in code. SOURCE_POOL1229 is unreserved candidate metadata only.')
 books=[];attempts=[]
 pool=read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json')['candidates']
 candidates=[dict(language='EN',book=b,url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt')for b in range(73746,74000)if b not in nums]+list(reversed(pool))
 for c in candidates:
  lang=c['language'];bid=c['book'];title=c.get('title','')
  if sum(x['language']==lang for x in books)>=2:continue
  if str(bid)in strings or (isinstance(bid,int)and bid in nums)or any(str(bid)==s or (isinstance(bid,str)and bid.startswith('RB:')and ('runeberg.org/'+bid[3:]+'/')in s)for s in strings)or (title and norm(title)in titles):continue
  clock('source_fetch');assert clock('stage0_budget')<1400
  raw=G/'books'/('book'+str(len(attempts))+'.raw');body=raw.with_suffix('.body.txt');entry={k:c[k]for k in ('language','book','url')};res['selected'].append(entry)
  try:
   txt=fetch(c['url'],raw)
   if lang=='EN':
    a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert a and z;head=txt[:a.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();text=txt[a.end():z.start()];lc={}
   else:
    assert re.search(r'<html[^>]+lang="fi"',txt);xref=[int(x)for x in re.findall(r'gutenberg.org/(?:ebooks/|files/|cache/epub/)(\d+)',txt)];assert not(set(xref)&nums)
    chunk=txt[txt.find('<div class="mw-content-ltr mw-parser-output"'):]
    if not chunk:chunk=txt[txt.find('<div class="mw-parser-output"'):]
    chunk=chunk.split('<!-- NewPP limit report')[0];assert chunk
    p=Text();p.feed(chunk);text=''.join(p.parts);words=collections.Counter(re.findall(r'[a-zäöå]+',text.lower()));lc={w:words[w]for w in ['ja','on','että','och','att','and','the']};assert lc['ja']+lc['on']+lc['että']>5*(lc['och']+lc['att']+1),lc
   assert norm(title)not in titles and norm(title)not in [norm(x['title'])for x in books];assert len(text)>5000
   body.write_text(text);entry.update(title=title,raw=pin(raw),body=pin(body),language_counts=lc,metadata_language='fi'if lang=='FI'else'en',unreserved=True);books.append(entry);print('SOURCE',lang,bid,title,flush=True)
  except Exception as e:entry['rejected']=repr(e)
  attempts.append(entry);dump('SOURCES1230',dict(books=books,attempts=attempts));dump('RESERVATIONS1230',res)
  if len(books)==4:break
 assert sum(x['language']=='EN'for x in books)==2
 dump('STAGE0_1230',dict(start=START.isoformat(),utc=utc(),elapsed=clock('stage0_done'),free_bytes=shutil.disk_usage(ROOT).free,EN=sum(x['language']=='EN'for x in books),FI=sum(x['language']=='FI'for x in books),Eye_bytes_read=False,workers=2))
 (ROOT/'notes/S3CONT_20261109.md').write_text('# S3CONT — step 1230, lane 2\n\nStart 2026-11-09T15:35:53Z; deadline 19:35:53Z. UTC elapsed is conservatively charged as awake time on the never-sleeping Mac. Two single-thread numerical workers maximum; 6 GiB launch / 3 GiB stop disk floors. Stage 0 pins and source reservations precede every plant.\n')
 checkpoint('stage0 pins fresh sources and RESERVATIONS1230')
if __name__=='__main__':main()
