from rf1017_common import *
OLD=ROOT/'results/marathon74_1012_20261104'
def metadata():
 names=subprocess.check_output(['git','ls-files','results','data/reference_texts'],text=True).splitlines();used=set();hashes=set();rows=[]
 def walk(z,key='',trail=()):
  if isinstance(z,dict):
   for k,v in z.items():walk(v,k.lower(),trail+(key,))
  elif isinstance(z,list):
   excluded=any(any(t in k for t in ['candidate','excluded','rejected','catalog'])for k in trail+(key,))
   if not excluded and any('reserv'in k or k in {'books','book_ids','source_books','used_books','used_ids','reserved_ids'}for k in trail+(key,)):
    used.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 10<int(v)<100000)
   for v in z:walk(v,key,trail)
  elif key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):used.add(int(z))
  elif isinstance(z,str):hashes.update(re.findall(r'\b[a-f0-9]{64}\b',z))
 for name in names:
  p=ROOT/name;bn=p.name
  if '/generated/'in name or any(t in name.lower()for t in ['jl964','longjob','long_job']):continue
  if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I):continue
  if re.search(r'output|witness|recount|result|eye',bn,re.I)or p.suffix not in ['.json','.jsonl','.md']:continue
  
  if ('1013' in name or '1015' in name) and not re.search(r'pin|source|reserv|manifest|freeze',bn,re.I):continue
  txt=p.read_text(errors='replace');before=set(used)
  try:
   if p.suffix=='.jsonl':
    for line in txt.splitlines():walk(json.loads(line))
   else:walk(json.loads(txt))
  except ValueError:used.update(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt)))
  hashes.update(re.findall(r'\b[a-f0-9]{64}\b',txt));rows.append(dict(path=name,sha256=sha(p),new_book_ids=sorted(used-before)))
 used.update(b['book']for b in read(OLD/'POWER_BOOKS1012.json')['books'])
 write(G/'RESERVATION_METADATA1017.json',rows)
 return used,hashes,rows

