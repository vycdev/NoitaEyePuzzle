"""Exact-path disk dependency audit, immutable pins and source reservations."""
from sh1223_common import *
import urllib.request,html,unicodedata,ast
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1223'}),timeout=20).read())
 return p.read_text(encoding='utf-8-sig')
def main():
 clock('stage0_start');initial=disk('start',False);commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines()
 # Read only tracked code and compact receipts selected by their step numbers.
 def later(p):return any(1186<=int(n)<=1222 for n in re.findall(r'(?<!\d)(\d{4})(?!\d)',p))
 audit=[p for p in names if later(p) and (p.startswith('scripts/') or p.startswith('results/')) and '/generated/' not in p and p.endswith(('.py','.cpp','.h','.json','.jsonl','.md'))]
 cached=read(R/'DISK1223_MANIFEST.json') if (R/'DISK1223_MANIFEST.json').exists() else None
 if cached:assert cached['origin']==commit and cached['audited_paths']==audit
 allowed1221=set(subprocess.check_output(['git','ls-tree','-r','--name-only','d5a68d1cc'],text=True).splitlines())
 forbidden1221=[p for p in audit if '1221' in p and p not in allowed1221]
 refs=cached['path_references'] if cached else [];imports=cached['import_dependencies'] if cached else []
 for p in ([] if cached else audit):
  if p in forbidden1221:continue
  raw=object_bytes('d5a68d1cc' if '1221' in p else commit,p).decode('utf-8',errors='replace')
  for line,txt in enumerate(raw.splitlines(),1):
   if re.search(r'(?:generated/)?(?:np1174|pg1178)/',txt):refs.append(dict(path=p,line=line,text=txt))
   if p.startswith('scripts/') and re.search(r'(?:from|import)\s+(?:np1174|pg1178)_',txt):imports.append(dict(path=p,line=line,text=txt))
 targets=[]
 for rel in ['generated/np1174','generated/pg1178']:
  p=ROOT/rel;files=[f for f in p.rglob('*') if f.is_file()] if p.exists() else [];targets.append(dict(path=rel,files=len(files),bytes=sum(f.stat().st_size for f in files),exact_files=[str(f.relative_to(ROOT)) for f in files]))
 if cached:targets=cached['targets'];initial=cached['initial_free_bytes']
 # A path mention is not automatically a read. Preserve exact referenced
 # files and imported dependency roots conservatively; delete whole only if
 # no possible consumer remains. Candidate files themselves are never opened.
 blockers=[dict(path=p,reason='Later1221file forbidden; dependency unknown, so future whole-subtree deletion is not authorized.')for p in forbidden1221]
 for x in refs:
  if not any(w in x['text'] for w in ['No pg1178','No np1174','protected=','No observed12GiB','oldnp1174/pg1178','No private fixture']):blockers.append(x)
 manifest=dict(utc=utc(),initial_free_bytes=initial,origin=commit,audited_paths=audit,path_references=refs,import_dependencies=imports,targets=targets,decision='KEEP_WHOLE_SUBTREES' if blockers or imports else 'DELETE_WHOLE_SUBTREES',blockers=blockers,deleted_bytes=0,rule='Only whole ignored subtrees, no later exact-path read/glob dependency. Folder-name mentions alone do not protect.',manifest_written_before_delete=True)
 dump('DISK1223_MANIFEST',manifest)
 if not blockers and not imports and not (R/'DISK1223_DELETION.json').exists():
  for x in targets:
   tracked=subprocess.check_output(['git','ls-files','--',x['path']],text=True);assert not tracked
   ignored=subprocess.run(['git','check-ignore','--stdin'],input='\n'.join(x['exact_files'])+'\n',capture_output=True,text=True,check=True)
   assert set(ignored.stdout.splitlines())==set(x['exact_files']),'NONIGNORED_CANDIDATE_FILE'
   if (ROOT/x['path']).exists():shutil.rmtree(ROOT/x['path'])
  manifest.update(deleted_bytes=sum(x['bytes'] for x in targets),free_bytes_after=shutil.disk_usage(ROOT).free);dump('DISK1223_DELETION',manifest)
 elif not (R/'DISK1223_DELETION.json').exists():dump('DISK1223_DELETION',dict(utc=utc(),deleted_bytes=0,reason='Exact-path consumer or imported dependency requires preservation',blockers=blockers,imports=imports,free_bytes_after=shutil.disk_usage(ROOT).free))
 pins=[]
 for p in ['scripts/m108_1216_engine.py','scripts/m108_1216_models.py','scripts/m108_1216_root.py','scripts/m108_1216_solver.py','scripts/m108_1216_replay.cpp','scripts/m108_1216_stage2.py','scripts/m108_1216_sources.py','scripts/m108_1216_null.py','results/marathon108_1216_20261109/HOSTS1216.json']:
  raw=object_bytes('cddc76945',p);a=pin(ROOT/p);assert a['sha256']==hashlib.sha256(raw).hexdigest();pins.append(a)
 old=ROOT/'results/pfxsplit_1209_20261108'
 for name in ['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}' for d in ['PFXWORD7','PFXCOUNT7'] for i in range(4)]:
  seal=read(old/f'SEAL_{name}.json');assert pin(ROOT/seal['input']['path'])==seal['input'];pins.extend([pin(old/f'SEAL_{name}.json'),seal['input']])
 copy_pins=[]
 for n in ['SPANAUDIT1221','SKELETON1221','TIE_PROVENANCE1221','CORE7511221']:
  p='results/copyspan_1221_20261109/'+n+'.json';raw=object_bytes('d5a68d1cc',p);dest=G/'pins'/(n+'.json');dest.write_bytes(raw);copy_pins.append(dict(commit='d5a68d1cc',path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 dump('PINS1223',dict(utc=utc(),base_commit='cddc76945',pins=pins,copyspan_commit='d5a68d1cc',copyspan=copy_pins,Eye_bytes_parsed=False))
 paths=[p for p in names if p.startswith('results/') and p.endswith('.json') and re.search(r'(?:^|_)RESERVATIONS?(?:\d|_|\.)',Path(p).name,re.I)]
 nums=set();strings=set();titles=set();metadata=[]
 def visit(x,field=''):
  if isinstance(x,dict):
   for k,v in x.items():visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,field)
  elif type(x)==int and 0<x<100000 and any(w in field.lower() for w in ['book','spare','ids','union','reserved','english','finnish']):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title' in field.lower():titles.add(norm(x))
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for p in paths:
  raw=object_bytes('d5a68d1cc' if '1221' in p else commit,p);visit(json.loads(raw));metadata.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_audit.json',dict(nums=sorted(nums),strings=sorted(strings),titles=sorted(titles)))
 selected=[];books=[];attempts=[];res=dict(utc=utc(),origin_commit=commit,metadata=metadata,selected=selected,provisional=True,no_plants=True,required_1222=[p for p in paths if '1222' in p],seeds=dict(variant=1223100000,admission=1223200000,root=1223300000,pilot=1223400000,gate=1223500000))
 dump('RESERVATIONS1223',res)
 # Distinct PG English works, and Finnish Runeberg yearly works. Record all
 # candidates before fetch; reject aliases by provider work and explicit title.
 fi=[]
 for catalog in ['radio','kansankal','kirjapaino','suomenmaa','valvoja','histarkist','oma']:
  try:
   txt=fetch('https://runeberg.org/'+catalog+'/',G/'books'/(catalog+'_catalog.html'))
   if 'lang="fi"' not in txt:continue
   fi += ['RB:'+catalog+'/'+y for y in dict.fromkeys(re.findall(r'href="(18\d\d|19\d\d)/',txt)) if not any(catalog+'/'+y in s for s in strings)]
  except Exception as e:attempts.append(dict(catalog=catalog,error=repr(e)))
 # Catalog-confirmed Finnish volumes beyond the exhausted year-volume menus.
 # Four encyclopedia volumes are separate volumes of one work, explicitly
 # not four independent author/book populations. The other two are serials.
 for work in ['pieni/1','pieni/2','pieni/3','pieni/4','suomala-46','asiamies','typografi']:
  if not any(work in s for s in strings):fi.append('RB:'+work)
 roles=['panel','panel','pilot','gate','gate','contrast']
 for lang,candidates in [('EN',[b for b in range(43000,43500) if b not in nums]),('FI',fi)]:
  n=0
  for b in candidates:
   assert clock('stage0_sources')<1200,'STAGE0_20_MIN_CAP'
   e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if lang=='EN' else 'https://runeberg.org/'+b[3:]+'/');selected.append(e);dump('RESERVATIONS1223',res)
   try:
    if lang=='EN':
     raw=G/f'books/PG{b}.raw.txt';txt=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert a and z
     head=txt[:a.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();body=G/f'books/PG{b}.body.txt';body.write_text(txt[a.end():z.start()])
    else:
     work=b[3:];stem=work.replace('/','_');idx=fetch(e['url'],G/'books'/(stem+'.html'));assert 'lang="fi"' in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);raw=G/'books'/(stem+'.raw.txt');txt=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+work,raw);assert '<html' not in txt[:500].lower();body=G/'books'/(stem+'.body.txt');body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)))
    assert body.stat().st_size>20000;assert norm(title) not in titles and norm(title) not in [norm(x['title']) for x in books]
    books.append(e|dict(title=title,raw=pin(raw),body=pin(body)));n+=1;dump('SOURCES1223',dict(utc=utc(),books=books,attempts=attempts));print('SOURCE',lang,b,title,flush=True)
    if n==len(roles):break
   except Exception as ex:e['role']='rejected_candidate';attempts.append(dict(book=b,error=repr(ex)))
  assert n==len(roles),(lang,n,attempts)
 res.update(provisional=False,validated_books=[x['book'] for x in books]);dump('RESERVATIONS1223',res);dump('SOURCES1223',dict(utc=utc(),books=books,attempts=attempts,source_law='Segmented A27 natural prose with frozen S2c ties, openings and mask; not unedited continuous text.'))
 dump('STAGE0_1223',dict(status='PASS',utc=utc(),elapsed=clock('stage0_complete'),free_bytes=disk('stage0_end'),deleted_bytes=read(R/'DISK1223_DELETION.json')['deleted_bytes']))
 (ROOT/'notes/S2CHOST_20261109.md').write_text('# S2CHOST — step1223, lane2\n\nStart 2026-11-09T08:00:07Z; four-hour conservative UTC/awake cap. Owned paths: scripts/sh1223_*, results/s2chost_1223_20261109, generated/sh1223 and the named pending handoff. Frozen COPYSPAN inputs are read only from Git d5a68d1cc. Stage0 pins the 1216 encoder, root, R, C++ and nine sealed packets without parsing Eye bytes.\n')
 checkpoint('stage0 disk audit pins and fresh source reservations')
if __name__=='__main__':main()
