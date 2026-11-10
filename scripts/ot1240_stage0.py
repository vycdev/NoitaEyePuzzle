"""Exact reservation audit, fresh public prose and immutable ACTDEC pins."""
from ot1240_common import *
import urllib.request,urllib.parse
from html.parser import HTMLParser
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def fetch(url,p):
 p=Path(p)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ACTDEC1240 public-domain prose research'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def audit():
 head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines();ids=set();titles=set();meta=[]
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():walk(b,a)
  elif isinstance(x,list):
   for v in x:walk(v,k)
  elif type(x)==int and 0<x<100000:ids.add('PG:'+str(x))
  elif isinstance(x,str):
   if 'title'in k.lower():titles.add(norm(x))
   for m in re.finditer(r'(?<![A-Za-z0-9])PG[: ]?(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'gutenberg.org/(?:cache/epub/|ebooks/)(\d+)',x):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'(?<![A-Za-z0-9])RB:([A-Za-z0-9_./-]+)',x):ids.add('RB:'+m[1].rstrip('/.'))
   for m in re.finditer(r'https?://fi.wikisource.org/wiki/([^\s"<>]+)',x):ids.add('WS:'+urllib.parse.unquote(m[1]).replace('_',' '))
   if x.startswith('WS:'):ids.add('WS:'+urllib.parse.unquote(re.sub(r'^WS:(?:fi:)?','',x)).replace('_',' '))
 for p in names:
  if 'RESERVATIONS'not in Path(p).name.upper():continue
  st=re.findall(r'(?<!\d)(1\d{3})(?!\d)',Path(p).name)
  if st and max(map(int,st))>1239:continue
  raw=subprocess.check_output(['git','show',head+':'+p])
  try:walk(json.loads(raw))
  except (json.JSONDecodeError,UnicodeDecodeError):walk(raw.decode('utf-8'))
  meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 out=dict(commit=head,metadata=meta,ids=sorted(ids),titles=sorted(titles),rule='Every committed filename containing RESERVATIONS through1239; exact numeric/PG/RB/WS tokens and normalized whole titles. Conservative numeric union. No substring ID filtering.')
 write(G/'reservation_audit.json',out);dump('RESERVATION_AUDIT1240',dict(commit=head,files=len(meta),IDs=len(ids),titles=len(titles),audit=pin(G/'reservation_audit.json'),metadata=meta));return ids,titles


# Boundary parser copied from BOUNDARY_CORRECTION1236; hard wraps are spaces.
class ParagraphText(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.out=[];self.skip=0
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='div' and ('mw-parser-output'in d.get('class','') or self.depth):self.depth+=1
  if self.depth and t in('script','style'):self.skip+=1
  if self.depth and t in('p','li','tr','h1','h2','h3'):self.out.append('\n\n')
  if self.depth and t=='br':self.out.append(' ')
 def handle_endtag(self,t):
  if self.depth and t in('script','style'):self.skip=max(0,self.skip-1)
  if self.depth and t=='div':self.depth-=1
 def handle_data(self,s):
  if self.depth and not self.skip:self.out.append(s.replace('\n',' '))
def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())
def paragraph_pool(raw):
 raw=raw.replace('\r\n','\n').replace('\r','\n')
 starts=[0]+[m.end()for m in re.finditer(r'\n[ \t]*\n[ \t\n]*',raw)]
 out={}
 for off in starts:
  s=normalize(raw[off:off+400])[:12]
  if len(s)==12:out.setdefault(s,dict(offset=off,kind='paragraph'))
 return out

def trees(pool,limit=64):
 # Natural paragraph strings only, with the same five-branch joins as BANK1236_SP.
 b2=collections.defaultdict(list);b5=collections.defaultdict(list);b9=collections.defaultdict(list)
 for s in sorted(pool):b2[s[:2]].append(s);b5[s[:5]].append(s);b9[s[:9]].append(s)
 out=[]
 for key,ce in sorted(b9.items()):
  if len({s[9]for s in ce})<2:continue
  for c in ce:
   for e in ce:
    if c[9]==e[9]:continue
    for b in b5[key[:5]]:
     if b[5]==c[5]:continue
     for d in b5[key[:5]]:
      if d[5]in(c[5],b[5]):continue
      for a in b2[key[:2]]:
       if a[2]==b[2]:continue
       out.append([a,a,a,b,c,d,e,e,e])
       if len(out)>=limit:return out
 return out

def main():
 clock('stage0_start');disk('stage0_start');au=read(G/'reservation_audit.json');ids=set(au['ids']);titles=set(au['titles']);books=[];attempts=[]
 fi=['Kirjava nauha','Kreikkalaisen tulkin seikkailut','Punapäiden yhdistys','Pahvikotelo','Seikkailu Norwoodissa','Thorin sillan ongelma','Viisi appelsiinin siementä','Varastettu sotilassalaisuus','Valtiosalaisuus','Verikoira','Kadonnut sulhanen','Paholaisen jalka','Punatukkaisten yhdistys','Viisi appelsiininsiementä','Sininen karbunkkeli','Paholaiskoira','Viimeinen tapaus','Tanssivat miehet','Tyhjä talo','Silver Blaze','Nainen salapolisina','Koulutalo','Myrskyn jälkeen','Joululle kotiin','Kahtalainen onni','Kaksi veljestä','Ensimmäiset ystäväni','Kultainen kovakuoriainen','Esimerkin vuoksi','Suurin totuus','Kertomus salapoliisin elämästä','Kultainen kovakuoriainen','Kirjava nauha','Keltaiset kasvot','Kreikkalaisen tulkin seikkailut','Kolme ylioppilasta','Kaksoisihminen','Kultaa','Kaunis Englannitar ja petetty salapoliisi','Kadonnut kilpa-ajohevonen','Elämän kasvojen edessä','Ensimmäiset markkinat','Hienoa sukua','Kolme sunnuntaita yhdessä viikossa','Kohtia teoksesta ”Työ”','Kapteeni John Adams kadonnut','Kertomus salapoliisin elämästä','Molokki','Murha mustetehtaassa','Amerikalaisen perijättären häät','Minna Canthin novellikokoelma']
 for title in fi:
  if sum(b['language']=='FI'for b in books)>=4:break
  if 'WS:'+title in ids or norm(title)in titles:continue
  try:
   url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));rp=G/'books'/('FI_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html');s=fetch(url,rp);pg={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/|etext/)(\d+)',s)};assert not any('PG:'+str(v)in ids for v in pg),'RESERVED_PG_CROSS_REFERENCE';parser=ParagraphText();parser.feed(s);body=html.unescape(''.join(parser.out));pool=paragraph_pool(body);tt=trees(pool);ct=collections.Counter(re.findall('[a-zäöå]+',body.lower()));assert len(body)>10000 and ct['ja']>=5 and tt,('INSUFFICIENT_NARRATIVE_OR_PARAGRAPH_TREE',len(body),len(pool),len(tt))
   bp=rp.with_suffix('.body.txt');bp.write_text(body);books.append(dict(book='WS:'+title,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),paragraphs=len(pool),trees=len(tt)));print('SOURCE',books[-1]['book'],len(body),len(pool),len(tt),flush=True)
  except Exception as ex:attempts.append(dict(title=title,error=repr(ex)));print('REJECT',title,repr(ex),flush=True)
 for bid in range(75708,78000):
  if sum(b['language']=='EN'for b in books)>=4:break
  if 'PG:'+str(bid)in ids:continue
  try:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp=G/'books'/f'PG{bid}.txt';s=fetch(url,rp);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title)not in titles;body=s[a.end():z.start()].replace('\r\n','\n');pool=paragraph_pool(body);tt=trees(pool);assert len(body)>30000 and tt,('NO_PARAGRAPH_TREE',len(body),len(pool));bp=G/'books'/f'PG{bid}.body.txt';bp.write_text(body);books.append(dict(book='PG:'+str(bid),title=title,language='EN',url=url,raw=pin(rp),body=pin(bp),paragraphs=len(pool),trees=len(tt)));titles.add(norm(title));print('SOURCE',books[-1]['book'],title,len(pool),len(tt),flush=True)
  except Exception as ex:attempts.append(dict(book=bid,error=repr(ex)));print('REJECT',bid,repr(ex),flush=True)
  assert len(attempts)<100,'SOURCE_ATTEMPT_CAP'
 assert len(books)==8,books
 for lang in('EN','FI'):
  for j,b in enumerate([b for b in books if b['language']==lang]):b['role']='development'if j<2 else'held_back_gate'
 dump('SOURCES1240',dict(utc=utc(),books=books,attempts=attempts,rule='Natural paragraph starts only, corrected blank-line/HTML boundaries; five-branch tree joined within each own book; no formulas, engineered opening strings or hard-wrap starts. Other source classes follow1238 edited-prose law. Development only language tables.'))
 pins=[]
 for rev,p in [('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','scripts/s3c1230_base_root.py'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json'),('b002da3ae','scripts/ad1238_solver.cpp')]:
  q=G/'pins'/Path(p).name;q.write_bytes(subprocess.check_output(['git','show',rev+':'+p]));pins.append(dict(commit=rev,source=p,local=pin(q)))
 bankroot=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/cribbank2_1236_20261109')
 for n in('BANK1236_SP','DECOYS1236_SP','FREEZE_BANK1236_SP','BOUNDARY_CORRECTION1236'):
  p=bankroot/(n+'.json');raw=p.read_bytes();pins.append(dict(external_read_only=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));(G/'pins'/(n+'.json')).write_bytes(raw)
 assert pins[-2]['sha256']=='b3d52f7ad9b0941fe53e2700332f7b0f5560f27c9fbadeb368bf827aa19c07e8'
 dump('PINS1240',dict(utc=utc(),pins=pins,A27_v3_rule_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',start=START.isoformat(),deadline=END.isoformat(),own_paths=OWN,input_allowlist='Pinned code and synthetic controls; reserved public source bytes; exact named1236bankfiles. No Eye or parent ciphertext until Stage3PASS and Stage4freeze. Off-limits cw1237 andmk1239 never accessed.'))
 dump('RESERVATIONS1240',dict(utc=utc(),books=books,seeds=[1240000000000,1240009999999],before_any_plant=True,audit=pin(R/'RESERVATION_AUDIT1240.json')));dump('STAGE0_1240',dict(utc=utc(),elapsed=clock('stage0_complete'),disk_free=disk('stage0_complete'),plants_generated=0));checkpoint('stage0 pinned bank sources reservations before plants')
if __name__=='__main__':main()
