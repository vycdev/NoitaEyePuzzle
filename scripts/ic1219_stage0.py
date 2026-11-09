"""Post-cleanup pins, disjoint source reservation and completed-ledger fold."""
from ic1219_common import *
from ic1219_disk import NAMES
import urllib.request,html,unicodedata

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 disk('fetch:'+p.name)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1219 public text'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('stage0_pins');pins=[];old=ROOT/'results/atlascarry_1217_20261109'
 expected=read(old/'PINS1217.json')['pins'];wanted=['scripts/m108_1216_models.py','scripts/m108_1216_root.py','scripts/m108_1216_stage2.py','scripts/m108_1216_stat.py','results/marathon108_1216_20261109/HOSTS1216.json','results/marathon108_1216_20261109/ROOT1216.json','results/marathon108_1216_20261109/ADMISSION1216.json','results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json']
 for p in expected:
  if p['path'] in wanted or '/inputs/' in p['path'] and ('lane2' in p['path'] or 'lane3' in p['path']):
   assert pin(Path(p['path']) if p['path'].startswith('/') else ROOT/p['path'])==p,p['path'];pins.append(p)
 freeze=read(old/'FREEZE1217.json')
 for key in ('host_freeze','binary','serializer','independent','independent_code','skeleton'):
  p=freeze[key];assert pin(ROOT/p['path'])==p;pins.append(p)
 for p in ['FREEZE1217.json','DEATH_CERTIFICATES1217.json','HYBRIDS1217.json']:pins.append(pin(old/p))
 for p in ('scripts/ac1217_models.py','scripts/ac1217_solver.cpp','scripts/ac1217_sources.py','scripts/ac1217_stage2.py','scripts/ac1217_stat.py'):pins.append(pin(ROOT/p))
 dump('PINS1219',dict(utc=utc(),pins=pins,Eye_hash_only=True,no_Eye_parse=True,origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
 tracked=subprocess.check_output(['git','ls-files','--',*['results/'+n for n in NAMES]],text=True).splitlines();paths=[p for p in tracked if 'RESERVATION' in Path(p).name.upper() or p.endswith('SOURCES1208.json')];nums=set();strings=set();titles=set();meta=[]
 def visit(x,field=''):
  if isinstance(x,dict):
   for k,v in x.items():visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,field)
  elif type(x)==int and 0<x<100000 and any(w in field.lower() for w in ('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title' in field.lower():titles.add(norm(x))
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for p in paths:
  visit(read(ROOT/p));meta.append(pin(ROOT/p))
 # Preserve the larger inherited union as well, without loading any plant.
 inherited=read(ROOT/'generated/ac1217/reservation_audit.json');nums.update(inherited['numeric_union']);strings.update(inherited['strings']);titles.update(inherited['titles'])
 write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=meta))
 cat=(ROOT/'generated/ac1217/books/all_catalog.html').read_text();fi=[]
 for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
  if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
  m=re.search(r'<a href="/([^"./]+)/">([^<]+)</a>',row)
  if m and m[1] not in ('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni') and not any('RB:'+m[1]==z for z in strings) and norm(m[2]) not in titles:fi.append('RB:'+m[1])
 en=[n for n in range(41000,41500) if n not in nums];selected=[];books=[];attempts=[]
 res=dict(utc=utc(),selected=selected,metadata=meta,inherited=pin(ROOT/'generated/ac1217/reservation_audit.json'),provisional=True,no_plants=True,seeds=dict(proof=1219100000,admission=1219200000,root=1219300000,pilot=1219400000,gate=1219500000));dump('RESERVATIONS1219',res)
 roles=['panel','panel','pilot','gate','gate','contrast']
 for lang,candidates in [('EN',en),('FI',fi)]:
  n=0
  for b in candidates:
   assert clock('source_fetch')<2100,'STAGE0_35MIN_CAP'
   e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if lang=='EN' else 'https://runeberg.org/'+b[3:]+'/');selected.append(e);dump('RESERVATIONS1219',res)
   try:
    stem='PG'+str(b) if lang=='EN' else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
    if lang=='EN':
     s=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
     h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
    else:
     ip=G/f'books/{stem}.index.html';idx=fetch(e['url'],ip);assert 'lang="fi"' in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html' not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
    assert len(text)>20000;assert norm(title) not in titles and norm(title) not in [norm(x['title']) for x in books]
    tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','och','det','the','and')}
    assert (counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)) if lang=='FI' else counts['the']>30 and counts['and']>30
    body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),language_content_counts=counts));n+=1;dump('SOURCES1219',dict(utc=utc(),books=books,attempts=attempts,no_plants=True));print(lang,b,title,counts,flush=True)
    if n==6:break
   except Exception as ex:attempts.append(dict(book=b,error=repr(ex)));e['role']='rejected_candidate'
  assert n==6,(lang,n)
 res.update(provisional=False,validated_books=[x['book'] for x in books]);dump('RESERVATIONS1219',res);dump('SOURCES1219',dict(utc=utc(),books=books,attempts=attempts,status='CONTENT_VERIFIED',no_plants=True))
 from ic1219_ledger import fold
 fold()
 dump('STAGE0_1219',dict(utc=utc(),elapsed=clock('stage0_done'),EN=6,FI=6,pins=len(pins),free_bytes=disk('stage0_done')))
 checkpoint('stage0 disk pins sources and completed ledger folds',True)
if __name__=='__main__':main()
