"""Fresh public numeric tables, frozen grammar and991 equality-class construction."""
from nfn994_common import *
from nfn994_models import domains,encode
from nfn994_physical import replay
import urllib.request
DOCS=['station_table.txt','buoyht.txt','cmanht.txt','non_ndbc_heights.txt']
def strip(raw,alpha):return ''.join(c if c in'0123456789'else'|'for c in raw)if alpha=='D11'else ''.join(c for c in raw if c in'0123456789')
def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines();selected=[];reserved=[]
 for p in paths:
  if any(z in p for z in ['jl964','joint_long_964','/generated/','a30fn993','a30_free_naming_993']):continue
  if not re.search(r'_(?:95[89]|96\d|97\d|98\d|99[0-2])_2026110[234]/',p)and not p.startswith('results/marathon66_20261103/'):continue
  if re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS)[^/]*\.json$',p):selected.append(p)
 for manifest,field in [('results/free_prior_menu_991_20261104/FRESHNESS991.json','metadata_files'),('results/fn_beam_977_20261103/SOURCE_FREEZE.json','registries')]:
  obj=json.loads(subprocess.check_output(['git','show','origin/main:'+manifest]))
  for row in obj.get(field,[]):
   p=row['path']
   if p in paths and '/generated/' not in p and not any(z in p for z in ['jl964','joint_long_964','993']):selected.append(p)
 selected=sorted(set(selected))
 # Read exact public source manifests only. Neither evaluator artifacts nor993 outputs.
 hashes=set();strings=set();rows=[]
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():strings.add(str(k));walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,str):strings.add(x);hashes.update(re.findall(r'(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])',x))
 for p in sorted(selected):
  raw=subprocess.check_output(['git','show','origin/main:'+p]);walk(json.loads(raw));rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 return hashes,strings,rows

def setup():
 clock('stage1_sources_before');t=time.monotonic();hashes,ids,rows=inventory();sources=[]
 for doc in DOCS:
  url='https://www.ndbc.noaa.gov/data/stations/'+doc;assert url not in ids
  p=G/'sources'/doc
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(errors='strict');norm={}
  for alpha in ALPH:
   text=strip(raw,alpha);assert len(text)>max(L)
   h=hashlib.sha256(text.encode()).hexdigest();assert h not in hashes,('historic_source_collision',url,alpha)
   (G/'sources'/(alpha+'_'+doc)).write_text(text);norm[alpha]=dict(sha256=h,characters=len(text))
  sources.append(dict(id=url,filename=doc,url=url,raw_sha256=sha(p),normalization=norm))
 write(R/'SOURCES994.json',dict(sources=sources,historical_lists=rows,collision_ids=[],collision_hashes=[],committed_source_lists=len(rows),excluded993='No993 output read or dependency; freshness limited to other committed958–992 manifests. Numeric NOAA URLs are distinct IDs from the inherited Gutenberg corpus prior.',source_law_sha256=sha(R/'NUMPORT994.md')))
 charge('source_inventory_and_downloads',time.monotonic()-t);clock('stage1_sources_checkpoint',docs=len(sources),lists=len(rows))

def grammar(seed):
 rng=random.Random(seed);rows=[]
 for _ in range(10000):
  lat=f'{rng.randrange(-90,91)}.{rng.randrange(10000):04d}';lon=f'{rng.randrange(-180,181)}.{rng.randrange(10000):04d}'
  rows.append(f'{lat} {lon} {rng.randrange(1900,2100):04d} {rng.randrange(1,13):02d} {rng.randrange(1,29):02d} {rng.randrange(1000000):06d}\n')
 return ''.join(rows)

def make(model,alpha,seed,kind,document=0):
 n=len(ALPH[alpha]);rng=random.Random(seed)
 if kind=='document':
  doc=read(R/'SOURCES994.json')['sources'][document%len(DOCS)];text=(G/'sources'/(alpha+'_'+doc['filename'])).read_text();source=doc['id']
 else:text=strip(grammar(seed),alpha);source=f'grammar994:{seed}'
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for b,c,t in TREE:
  for j in range(t):join(OFF[b]+j,OFF[c]+j)
 for b,s,c,t,le in PAIRS:
  for j in range(le):join(OFF[b]+s+j,OFF[c]+t+j)
 ids=[root(x)for x in range(1027)];values={};origins={};edges=set();windows=[]
 for b,c,t in TREE:
  x,y=ids[OFF[b]+t],ids[OFF[c]+t];assert x!=y;edges.add(tuple(sorted((x,y))))
 for b in range(9):
  off=rng.randrange(len(text)-L[b]);windows.append(off)
  for j in range(L[b]):
   x=ids[OFF[b]+j]
   if x in values:continue
   forbidden={values[y if x==z else z]for z,y in edges if x in(z,y)and(y if x==z else z)in values};pos=off+j
   while ALPH[alpha].index(text[pos%len(text)])in forbidden:pos+=1
   values[x]=ALPH[alpha].index(text[pos%len(text)]);origins[x]=pos%len(text)
 pt=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)];geometry(pt)
 keyrng=random.Random(seed+1000);w=[keyrng.choice(d)for d in domains(model,n)];q=list(range(83));keyrng.shuffle(q);ct=encode(model,w,q,pt,n)
 validate_framing(ct);assert all(x!=y for b in ct for x,y in zip(b,b[1:]));replay(model,w,q,pt,ct,n)
 return dict(model=model,alpha=alpha,seed=seed,kind=kind,source=source,source_normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),windows=windows,ids=ids,origins=origins,text=pt,w=w,q=q,passages=18,forks=36),ct
if __name__=='__main__':setup()
