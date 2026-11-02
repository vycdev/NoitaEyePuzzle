"""Prepare public books; no generator/observer code imported."""
import datetime,hashlib,json,pathlib,re,time,urllib.request
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'
t=time.monotonic()
paths=[pathlib.Path(n) for n in (G/'exposure_paths.txt').read_text().splitlines()]
patterns={'U2':re.compile(r'Glittering Plain|Hallblithe|pg[_-]?2565\b|ebooks[/=_-]2565\b|"book"\s*:\s*2565\b',re.I),'U3':re.compile(r'Ennen ja nykyään|Ongelin|pg[_-]?15988\b|ebooks[/=_-]15988\b|"book"\s*:\s*15988\b',re.I)}
hits={k:[] for k in patterns}
for p in paths:
 s=p.read_text(errors='replace')
 for key,pat in patterns.items():
  if pat.search(s):hits[key].append(str(p))
books={}
p=pathlib.Path('data/reference_texts/newton_ms28_english_tablet.txt');b=p.read_bytes()
books['U1']={'title':'Newton English Tablet','language':'en','path':str(p),'url':'https://webapp1.dlib.indiana.edu/newton/mss/norm/ALCH00017','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'exposure':'REUSED_894_UNTOUCHED_BOOK; fresh899 seeds would be required','ready':True}
for key,n,title,lang in [('U2',2565,'The Story of the Glittering Plain','en'),('U3',15988,'Ennen ja nykyään 1','fi')]:
 url=f'https://www.gutenberg.org/ebooks/{n}.txt.utf-8'
 record={'title':title,'language':lang,'gutenberg':n,'url':url,'metadata_url':f'https://www.gutenberg.org/ebooks/{n}','exposure_hits':hits[key],'exposure':'NO_RECORDED_PRIOR_SOURCE_USE' if not hits[key] else 'EXPOSURE_HIT_REQUIRES_ADJUDICATION','ready':False}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-step899-public-source-audit'})
  with urllib.request.urlopen(req,timeout=45) as r:raw=r.read();record['resolved_url']=r.url
  path=G/f'pg{n}.txt';path.write_bytes(raw)
  record.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),path=str(path.relative_to(P.parent.parent)),ready=not hits[key])
 except Exception as e:record['error']=str(e);record['exposure']='NOT_RUN_DOWNLOAD_ERROR'
 books[key]=record
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reference_texts_first_check':{'kalevala_english_pg5186.txt':'EXPOSED_STUDY_BOOK','kalevala_finnish_pg7000.txt':'EXPOSED_STUDY_BOOK','newton_ms28_english_tablet.txt':'U1, already894 untouched'},'study_ids':[1400,1342,5186,11940,13691,13920,36190,7000,45046],'scope':'Targeted candidate title/ID/author scan of the explicit tracked notes and book/input/source/corpus/manifest JSON allowlist. Does not establish absence from unrecorded experiments. Files in scratch/raw/truth were neither searched nor opened. Only the allowlisted public reference files were considered locally.','exposure_allowlist':{'path':str((G/'exposure_paths.txt').relative_to(P.parent.parent)),'n':len(paths),'sha256':hashlib.sha256((G/'exposure_paths.txt').read_bytes()).hexdigest()},'books':books,'untouched_packets_encrypted':0,'pre_stage2':True,'seconds':time.monotonic()-t}
(P/'BOOKS.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps(result,indent=2,ensure_ascii=False))
