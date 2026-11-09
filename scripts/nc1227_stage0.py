from nc1227_common import *
import html,unicodedata,urllib.request
REV='02816852c407338be5193611bb5f360693513c58'
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 clock('fetch:'+p.name,True)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1227 public text'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('stage0',True);old=read(ROOT/'results/coreskel3_1225_20261109/PINS1225.json')
 paths=['SKELETON1225.json','TRANSPORT_VALIDATION_FREEZE1225.json','RESERVATIONS1225.json','RESERVATIONS_SUPPLEMENT1225.json','SOURCES1225.json']
 pins=[pin(ROOT/'results/coreskel3_1225_20261109'/p)for p in paths]+[pin(ROOT/'scripts'/p)for p in ['ck1225_transport.py','ck1225_factor.py','ck1225_dihedral.py','ck1225_union.py','ck1225_transport_qa.py']]
 dump('PINS1227',dict(revision=REV,pins=pins,Eye_inherited_seal=old['Eye'],parents_inherited_seals=old['parents'],Eye_parent_bytes_read=0,framing=SK['framing'],start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat()))
 audit=read(ROOT/'generated/ck1225/reservation_audit.json');nums=set(audit['numeric_union']);strings=set(audit['strings']);titles=set(audit['titles']);metadata=[];seed_intervals=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   if len(x)==2 and all(type(v)is int for v in x) and max(x)>100000:seed_intervals.append(x)
   for a in x:visit(a,k)
  elif type(x)is int and 0<x<100000 and any(a in k.lower()for a in ('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in k.lower():titles.add(norm(x))
   for a in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(a[1]))
 exact=['results/coreskel3_1225_20261109/RESERVATIONS1225.json','results/coreskel3_1225_20261109/RESERVATIONS_SUPPLEMENT1225.json','results/coreskel3_1225_20261109/SOURCES1225.json','results/relabeljoin_1224_20261109/RESERVATIONS1224.json','results/relabeljoin_1224_20261109/SOURCES1224.json','results/contgate_1226_20261109/RESERVATIONS1226.json','results/contgate_1226_20261109/SOURCES1226.json']
 for p in exact:
  b=subprocess.check_output(['git','show',REV+':'+p]);visit(json.loads(b));metadata.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),reservation_metadata_only=True))
 seeds={k:[3122700000+i*100000,3122700000+(i+1)*100000-1]for i,k in enumerate(['pilot','null','oracle','AB','gate','contrasts','tail'])}
 assert all(b<x or y<a for a,b in seeds.values()for x,y in seed_intervals)
 write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=metadata,seed_intervals=seed_intervals))
 res=dict(utc=utc(),seeds=seeds,metadata=metadata,inherited_audit=pin(ROOT/'generated/ck1225/reservation_audit.json'),audit=pin(G/'reservation_audit.json'),selected=read(R/'RESERVATIONS1227.json').get('selected',[]) if (R/'RESERVATIONS1227.json').exists() else [],no_plants=True)
 dump('RESERVATIONS1227',res)
 catalog=(ROOT/'generated/ac1217/books/all_catalog.html').read_text();fi=[]
 for row in re.findall(r'<tr\b.*?</tr>',catalog,re.S):
  if 'alt="fi"'not in row or 'alt="Book"'not in row:continue
  a=re.search(r'<a href="/([^"./]+)/">([^<]+)</a>',row)
  if a and 'RB:'+a[1]not in strings and norm(a[2])not in titles:fi.append('RB:'+a[1])
 fi=['RB:typografi','RB:radio/1924','RB:radio/1925','RB:radio/1926','RB:radio/1927','RB:radio/1928']
 books=[];attempts=[]
 for lang,candidates in [('EN',[n for n in range(73500,74500)if n not in nums]),('FI',fi)]:
  count=0
  for b in candidates:
   if b in (nums if type(b)is int else strings):continue
   assert clock('sources')<1400,'STAGE0_25MIN'
   url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'if lang=='EN'else'https://runeberg.org/'+b[3:]+'/'
   e=dict(book=b,language=lang,url=url);res['selected'].append(e);dump('RESERVATIONS1227',res)
   try:
    stem='PG'+str(b)if lang=='EN'else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
    if lang=='EN':
     s=fetch(url,raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
    else:
     idx=fetch(url,G/f'books/{stem}.index.html');parent=fetch('https://runeberg.org/'+b[3:].split('/')[0]+'/',G/f'books/{b[3:].split("/")[0]}.index.html');assert 'lang="fi"'in parent;title=html.unescape(re.search('<title>(.*?)</title>',parent,re.S)[1])+' '+b.split('/')[-1];s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html'not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
    assert len(text)>20000 and norm(title)not in titles
    tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));cc={k:tok[k]for k in ('ja','että','och','the','and')};assert (cc['ja']>=20 and cc['että']>=2 and cc['ja']>4*(cc['och']+1))if lang=='FI'else cc['the']>30 and cc['and']>30
    body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),language_counts=cc));print(lang,b,title,flush=True);count+=1
    if count==2:break
   except Exception as ex:attempts.append(dict(book=b,error=repr(ex)));print('source reject',b,repr(ex),flush=True)
  assert count==2,(lang,count)
 assert all(b['book']not in (nums if type(b['book'])is int else strings)for b in books),'SOURCE_ID_ALREADY_RESERVED'
 dump('SOURCES1227',dict(books=books,attempts=attempts,no_plants=True));res.update(validated_books=[x['book']for x in books],no_plants=True);dump('RESERVATIONS1227',res)
 dump('NOVELTY1227',dict(nearest=['new2161/new2169','1166 forms','1179 forms','CLOSURE_QA1222','TRANSPORT1225','new2171'],difference='Minimum target-cell deletion from actual S3 copy transport equations under common arbitrary naming. Earlier form banks choose text templates; autonomous replay closure uses source-position transport; V_FREE1223 removes an entrance reset rather than releasing plaintext variant cells.',pool_sizes={k:len(v)for k,v in POOLS.items()},target_source_overlap=60,warning='A changed source-target cell can affect outgoing copy ties as well; pilot must measure, not assume, count and localization power.'))
 # Fold only committed pending rows present at task start.
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();fold=[]
 for name in subprocess.check_output(['git','ls-tree','-r','--name-only',REV,'notes/pending'],text=True).splitlines():
  if not name.endswith('_IDEAS_ROWS.md'):continue
  p=ROOT/name;b=subprocess.check_output(['git','show',REV+':'+name]);text+='\n\n<!-- FOLDED1227 '+name+' '+hashlib.sha256(b).hexdigest()+' -->\n'+b.decode();fold.append(name);p.unlink()
 text+='\n\n### NEARCOPY step1227 scope corrections\n\n|Tier1|Hypothesis and test|Outcome|\n|---|---|---|\n|new2171|SADDLE_REFRACTION83 V_FREE_TRANSPORT1 recovery|Published 1223 gate PASS 4/4; Eye UNSAT 83.447s, four parents UNSAT, four contrasts SAT; packet-level copy caveat retained. V_FREE releases entrance reset, not near-copy cells.|\n|new2168|Zero-bit homogeneous public-chart entrance tail|Retired by 1225 exact cyclic/dihedral/identity certificates; mixed-window union stays UNKNOWN. Near-copy relaxation is a new scope.|\n'
 ledger.write_text(text);dump('LEDGER_FOLD1227',dict(paths=fold));dump('STAGE0_1227',dict(utc=utc(),awake_seconds=clock('stage0_done'),Eye_parent_bytes_read=0,books=len(books)))
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);checkpoint('stage0 pins fresh sources reservations and ledger',True)
if __name__=='__main__':main()
