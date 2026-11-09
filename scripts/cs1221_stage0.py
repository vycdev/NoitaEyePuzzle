"""Exact pins and public source reservations, without Eye parsing."""
from cs1221_common import *
import urllib.request,html,unicodedata

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 disk('fetch:'+p.name,True)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1221 public text'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('stage0');ps=[]
 old=ROOT/'results/isocopy_1219_20261109';at=ROOT/'results/atlascarry_1217_20261109'
 paths=[ROOT/'results/skelr_1205_20261108/SKELETON1205.json',*[old/(s+'.json') for s in ('ISOCOPY1219','PROOFS1219','FREEZE1219','COPY_CERTIFICATES1219')],*[at/(s+'.json') for s in ('HYBRIDS1217','DEATH_CERTIFICATES1217')],*[ROOT/('scripts/'+s) for s in ('ic1219_models.py','ic1219_engine.py','ic1219_solver.cpp','ic1219_replay.cpp','ic1219_sources.py','ac1217_models.py','ac1217_engine.py','ac1217_solver.cpp','ac1217_sources.py','m61_core751.cpp','efrt959_nulls.py','m62_null_kernel.cpp','m62_null_detect.cpp')],ROOT/'results/map_transport_20261102/MAPW_SIDES.json',ROOT/'results/eye_framing_redteam_959_20261103/NULL_FRESH.json']
 # Resolve the exact validation receipt from the already pinned null source's ledger if renamed.
 for p in paths:
  if p.exists():ps.append(pin(p))
  else:print('MISSING_PIN',p,flush=True)
 for p in read(old/'PINS1219.json')['pins']:
  if p['path'].endswith('cd1186/inputs/eye_cached.json') or re.search(r'Eye_PFX(?:WORD|COUNT)7_parent[0-3]\.json$',p['path']):
   got=pin(p['path']);assert got==p;ps.append(got)
 assert sum('/inputs/' in p['path'] for p in ps)==9
 # The active1216 filesystem paths are untouched. Frozen Git object bytes only.
 for s in ('scripts/m108_1216_models.py','results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json','results/marathon108_1216_20261109/COUNTING1216.json'):
  z=gitread(s);p=G/'cache'/Path(s).name;p.write_text(z);ps.append(pin(p)|dict(git_source=s,git_revision='ad2faa837',live_path_untouched=True))
 dump('PINS1221',dict(utc=utc(),pins=ps,Eye_hash_only=True,Eye_parses=0,origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
 nums=set();strings=set();titles=set();meta=[]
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
 inherited=read(ROOT/'generated/ic1219/reservation_audit.json');nums.update(inherited['numeric_union']);strings.update(inherited['strings']);titles.update(inherited['titles'])
 for folder in ('isocopy_1219_20261109','cribjob_1218_20261109','cribjob2_1220_20261109'):
  for name in ('RESERVATIONS1219.json','SOURCES1219.json','RESERVATIONS1218.json','SOURCES1218.json','RESERVATIONS1220.json','SOURCES1220.json'):
   p=ROOT/'results'/folder/name
   if p.exists():visit(read(p));meta.append(pin(p))
 write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=meta,inherited=pin(ROOT/'generated/ic1219/reservation_audit.json')))
 cat=(ROOT/'generated/ac1217/books/all_catalog.html').read_text();fi=[]
 for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
  if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
  m=re.search(r'<a href="/([^"./]+)/">([^<]+)</a>',row)
  if m and m[1] not in ('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni') and not any('RB:'+m[1]==z for z in strings) and norm(m[2]) not in titles:fi.append('RB:'+m[1])
 en=[n for n in range(41500,42000) if n not in nums];selected=[];books=[];attempts=[];roles=['panel','panel','pilot','gate','gate','contrast']
 res=dict(utc=utc(),selected=selected,provisional=True,audit=pin(G/'reservation_audit.json'),scope='Conservative inherited1204-1218 union plus1219/1220source metadata; no active lane implementation or job paths touched',seeds=dict(proof=1221100000,validation=1221200000,admission=1221300000,root=1221400000,pilot=1221500000,gate=1221600000));dump('RESERVATIONS1221',res)
 for lang,candidates in [('EN',en),('FI',fi)]:
  n=0
  for b in candidates:
   assert clock('source_fetch')<1500,'STAGE0_25MIN_CAP'
   e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if lang=='EN' else 'https://runeberg.org/'+b[3:]+'/');selected.append(e);dump('RESERVATIONS1221',res)
   try:
    stem='PG'+str(b) if lang=='EN' else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
    if lang=='EN':
     s=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
    else:
     ip=G/f'books/{stem}.index.html';idx=fetch(e['url'],ip);assert 'lang="fi"' in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html' not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
    assert len(text)>20000;assert norm(title) not in titles and norm(title) not in [norm(x['title']) for x in books];tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','och','det','the','and')}
    assert (counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)) if lang=='FI' else counts['the']>30 and counts['and']>30
    body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),language_content_counts=counts));n+=1;dump('SOURCES1221',dict(books=books,attempts=attempts));print(lang,b,title,flush=True)
    if n==6:break
   except Exception as ex:attempts.append(dict(book=b,error=repr(ex)));e['role']='rejected_candidate'
  assert n==6,(lang,n)
 res.update(provisional=False,validated_books=[x['book'] for x in books]);dump('RESERVATIONS1221',res);dump('SOURCES1221',dict(utc=utc(),books=books,attempts=attempts,status='CONTENT_VERIFIED',no_plants=True))
 from cs1221_ledger import fold
 fold();dump('STAGE0_1221',dict(utc=utc(),elapsed=clock('stage0_done'),free_bytes=disk('stage0_done'),pins=len(ps),sources=12));checkpoint('stage0 pins reservations and shared ledger',True)
if __name__=='__main__':main()
