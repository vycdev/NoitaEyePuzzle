"""Exact-version pins, metadata-only reservations and public source preparation."""
from cg1226_common import *
import urllib.request,html,unicodedata
BASE='fe538a778';OLD=ROOT/'results/s2chost_1223_20261109'
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1226'}),timeout=20).read())
 return p.read_text(encoding='utf-8-sig')
def main():
 clock('stage0');free=disk('start');dump('START1226',dict(utc=START.isoformat(),deadline=DEADLINE.isoformat(),free_bytes=free,worker_limit=2,never_sleeping_UTC_charged_as_awake=True))
 paths=['scripts/sh1223_'+x for x in ['common.py','models.py','transport.py','transport_root.py','transport_solver.py','transport_replay.cpp','sources.py','matched.py','gate.py','priority.py']]
 paths += ['results/s2chost_1223_20261109/'+x+'.json' for x in ['PILOT1223_1','PILOT1223_2','PILOT1223_3','SCHEDULER_FINAL1223','GATE_BUDGET_AMENDMENT1223','PARENTS1223','FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1','EYE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1']+['ROUND1223_'+str(j) for j in range(1,10)]+['ROUND_FREEZE1223_'+str(j) for j in range(1,10)]]
 pins=[]
 for p in paths:
  raw=object_bytes(BASE,p);assert hashlib.sha256(raw).hexdigest()==pin(ROOT/p)['sha256'];pins.append(pin(ROOT/p))
 admissions=sum(len(read(OLD/f'ROUND1223_{j}.json')['admitted'])for j in range(1,10));assert admissions==34
 ef=read(OLD/'FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1.json');parents=read(OLD/'PARENTS1223.json')
 dump('PINS1226',dict(utc=utc(),base=BASE,pins=pins,admitted=admissions,Eye_commitment=ef['Eye_input'],parents=parents['rows'],Eye_bytes_read=False,scope='No1224/1225scientificresult; reservationmetadataonly.'))
 commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines()
 paths=[p for p in names if p.startswith('results/')and p.endswith('.json')and re.search(r'(?:^|_)RESERVATIONS?(?:\d|_|\.)',Path(p).name,re.I)]
 nums=set();strings=set();titles=set();seed_ints=set();metadata=[]
 def visit(x,field=''):
  if isinstance(x,dict):
   for k,v in x.items():visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,field)
  elif type(x)==int:
   seed_ints.add(x)
   if 0<x<100000 and any(w in field.lower()for w in ['book','spare','ids','union','reserved','english','finnish']):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in field.lower():titles.add(norm(x))
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for p in paths:
  raw=object_bytes(commit,p);visit(json.loads(raw));metadata.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 seed=1226000000000;assert all(not seed-10000000<=n<=seed+10000000 for n in seed_ints);assert not any('122600000' in s for s in strings)
 write(G/'reservation_audit.json',dict(book_ids=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_integers=sorted(seed_ints)))
 res=dict(utc=utc(),origin=commit,metadata=metadata,selected=[],seed_range=[seed,seed+9999999],source_check='Providerworkandnormalizedtitle disjoint from all committed reservationmetadata through1225.',fresh_seeds=True);dump('RESERVATIONS1226',res)
 books=[];attempts=[]
 def save():dump('SOURCES1226',dict(utc=utc(),books=books,attempts=attempts,source_law='Pinned1223S2csegmentedA27source; no corpus supplied to puzzledecoder.'))
 candidates=[('EN',b)for b in range(46326,46800)if b not in nums]
 fi=[]
 idx=fetch('https://runeberg.org/katalog.html',G/'books/full_catalog.html')
 for row in re.findall(r'<tr[^>]*>(.*?)</tr>',idx,re.S):
  if '/flags/fi.gif'not in row:continue
  links=re.findall(r'href="/([^"/]+)/"',row)
  if links:
   work=links[0]
   if not any(work in s for s in strings):fi.append(work)
 candidates += [('FI','RB:'+b)for b in fi]
 counts=collections.Counter()
 for lang,b in candidates:
  if counts[lang]>=2:continue
  assert clock('source_fetch')<1100,'STAGE0_TIME';entry=dict(language=lang,book=b,role='gate',url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'if lang=='EN'else'https://runeberg.org/'+b[3:]+'/');res['selected'].append(entry);dump('RESERVATIONS1226',res)
  try:
   if lang=='EN':
    raw=G/f'books/PG{b}.raw.txt';txt=fetch(entry['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert a and z;head=txt[:a.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();body=G/f'books/PG{b}.body.txt';body.write_text(txt[a.end():z.start()])
   else:
    work=b[3:];stem=work.replace('/','_');idx=fetch(entry['url'],G/'books'/(stem+'.html'));assert 'lang="fi"'in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);raw=G/'books'/(stem+'.raw.txt');txt=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+work,raw);assert '<html'not in txt[:500].lower();body=G/'books'/(stem+'.body.txt');body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)))
   assert body.stat().st_size>20000;assert norm(title)not in titles and norm(title)not in [norm(x['title'])for x in books];books.append(entry|dict(title=title,raw=pin(raw),body=pin(body)));counts[lang]+=1;save();print('SOURCE',lang,b,title,flush=True)
  except Exception as e:entry['role']='rejected_candidate';attempts.append(dict(book=b,error=repr(e)));save()
  if counts['EN']==counts['FI']==2:break
 assert counts['EN']==counts['FI']==2,dict(counts)
 res.update(validated_books=[x['book']for x in books],complete=True);dump('RESERVATIONS1226',res);save()
 # Corrected call-by-call scheduler, never multiply cap by four waves.
 def fits(remaining,cap):return remaining>=cap+8+3600+1500+60
 tests=[dict(remaining=6000,cap=800,expected=True),dict(remaining=5968,cap=800,expected=True),dict(remaining=5967,cap=800,expected=False),dict(remaining=9000,cap=3600,expected=True)]
 for t in tests:assert fits(t['remaining'],t['cap'])==t['expected']
 dump('SCHEDULER1226',dict(policy='Schedule next fullgatecall iff itsfrozencap+8slaunch+3600sEye+1500scloseout+60scheckpoint fits; recheck each call; no four-wave multiplier.',fault_tests=tests,all_pass=True))
 dump('STAGE0_1226',dict(utc=utc(),seconds=clock('stage0_complete'),free_bytes=disk('stage0_end'),status='PASS'))
 (ROOT/'notes/CONTGATE_20261109.md').write_text('# CONTGATE — step 1226, lane 2\n\nStart 2026-11-09T11:45:53Z; deadline 15:45:53Z. At most two single-thread numerical workers. Owned files: scripts/cg1226_*, results/contgate_1226_20261109, generated/cg1226 and notes/pending/step1226_IDEAS_ROWS.md. No step 1224/1225 result is an input; only committed reservation metadata are read.\n')
 checkpoint('stage0 pins reservations and scheduler fault tests')
if __name__=='__main__':main()
