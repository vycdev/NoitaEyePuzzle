"""Prospective pins and public-book reservations; no Eye input is opened."""
from m109_1222_common import *
import urllib.request,unicodedata,html
def norm(x):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(x).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 disk('fetch:'+p.name)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch1222 public books'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('stage0');disk('stage0');pins=[]
 for p in ['scripts/m61_core751.cpp','results/natural_forms_20261102/vendor/core751.cpp','results/crib_rung_20261102/FORM.json','results/map_transport_20261102/MAPW_SIDES.json','scripts/efrt959_nulls.py','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp','results/eye_framing_redteam_959_20261103/NULL_FRESH.json','scripts/ud1100_screen.py','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','scripts/ic1219_root.py','scripts/ic1219_engine.py','scripts/ic1219_stage2.py','scripts/ac1217_stage2.py','scripts/ac1217_replay.cpp','scripts/ic1219_stat.py','results/isocopy_1219_20261109/PINS1219.json','results/skelr_1205_20261108/READABILITY1205.json','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/m96_1141_countgate.py']:
  if(ROOT/p).exists():pins.append(pin(ROOT/p))
 inherited=read(ROOT/'results/isocopy_1219_20261109/PINS1219.json')['pins'];ad=[p for p in inherited if p['path'].endswith('/ADMISSION_FREEZE1216.json')];eye=[p for p in inherited if p['path'].endswith('/cd1186/inputs/eye_cached.json')];assert len(ad)==len(eye)==1
 dump('PINS1222',dict(utc=utc(),pins=pins,admission1216_inherited_pin=ad[0],Eye_inherited_pin=eye[0],forbidden_1216_files_opened=False,Eye_bytes_read=0,origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
 dump('ISOTARGET1222',dict(utc=utc(),status='PROSPECTIVE_RULE_FROZEN_NO_EYE_BYTES',candidates=read(ROOT/'results/crib_rung_20261102/FORM.json')['passages'],rule='For each original core751 clause, one assertion pattern(left)==pattern(right); keep whole clause iff true. No extension, clipping, offset search or S2-window audit. Stage2 first access after MARATHON1222 and ROOT_FREEZE1222 are pushed.',ordering_resolution='Stage0 Eye validation deferred to Stage2 to honor the stricter before-any-Eye-byte Stage1 freeze.'))
 old=read(ROOT/'results/atlascarry_1217_20261109/RESERVATIONS1217.json');meta=[ROOT/x['path']for x in old['metadata']if not any(z in x['path']for z in('marathon108_1216','copyspan_1221','cs1221'))]
 meta +=[ROOT/'results/isocopy_1219_20261109/RESERVATIONS1219.json']
 meta +=[ROOT/x['path']for x in read(meta[-1])['metadata']if not any(z in x['path']for z in('marathon108_1216','copyspan_1221','cs1221'))]
 nums=set();strings=set();titles=set();used=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   for y in x:visit(y,k)
  elif type(x)==int and 0<x<100000 and any(w in k.lower()for w in('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in k.lower():titles.add(norm(x))
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for p in sorted(set(meta)):
  if p.exists():visit(read(p));used.append(pin(p))
 # Never open 1221 paths. Reserve a private namespace of public book IDs and
 # later verify title/content against all permitted inherited reservations.
 # 1216 selections are already included in the permitted1217 reservation.
 visit(old);res=dict(utc=utc(),metadata=used,excluded_paths=['all m108_1216/marathon108_1216 paths','all cs1221/copyspan_1221 paths','all cj1220/job-slot paths'],numeric_union=sorted(nums),selected=[],no_plants=True,disjointness_scope='All accessible permitted reservations through1219. 1220/1221 metadata is prohibited; cannot certify their unpublished selection. Selected titles and IDs are checked against inherited union; cross-lane1220/1221 disjointness remains externally unverifiable without violating task boundary.')
 dump('RESERVATIONS1222',res);cat=fetch('https://runeberg.org/katalog.html',G/'books/catalog.html');fi=[]
 for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
  if 'alt="fi"'not in row or 'alt="Book"'not in row:continue
  m=re.search(r'<a href="/([^".]+?)/">([^<]+)</a>',row)
  if m and 'RB:'+m[1]not in strings and norm(m[2])not in titles and m[1]not in('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni'):fi.append('RB:'+m[1])
 books=[];attempts=[];roles=['panel','panel','pilot','gate','gate','contrast']
 for lang,candidates in [('EN',[n for n in range(52300,53000)if n not in nums]),('FI',fi)]:
  n=0
  for b in candidates:
   assert clock('source_fetch')<1200,'STAGE0_20MIN_LIMIT'
   e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'if lang=='EN'else'https://runeberg.org/'+b[3:]+'/');res['selected'].append(e);dump('RESERVATIONS1222',res)
   try:
    stem='PG'+str(b)if lang=='EN'else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
    if lang=='EN':
     s=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
     h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
    else:
     idx=fetch(e['url'],G/f'books/{stem}.index.html');assert 'lang="fi"'in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html'not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
    assert len(text)>20000 and norm(title)not in titles and norm(title)not in[norm(x['title'])for x in books]
    tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k]for k in('ja','että','och','det','the','and')};assert(counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1))if lang=='FI'else counts['the']>30 and counts['and']>30
    body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),content_counts=counts));n+=1;dump('SOURCES1222',dict(books=books,attempts=attempts));print(lang,b,title,counts,flush=True)
    if n==6:break
   except Exception as ex:attempts.append(dict(book=b,error=repr(ex)));e['role']='rejected'
  assert n==6,(lang,n,len(candidates))
 res.update(validated_books=[x['book']for x in books],provisional=False);dump('RESERVATIONS1222',res);dump('SOURCES1222',dict(utc=utc(),books=books,attempts=attempts,status='CONTENT_VERIFIED'))
 dump('STAGE0_1222',dict(utc=utc(),seconds=clock('stage0_complete'),free_bytes=disk('stage0_complete'),no_Eye_bytes=True))
 checkpoint('stage0 pins target rule and disjoint public source reservations')
if __name__=='__main__':main()
